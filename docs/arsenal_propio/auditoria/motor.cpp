// Banco de diagnóstico para Endless Sky 0.11.4. Enlaza los objetos originales.
// -fno-access-control se aplica únicamente a esta unidad de traducción para leer
// el estado del motor y preparar los escenarios. No se cambia el código del juego.
#include "AI.h"
#include "CargoHold.h"
#include "Command.h"
#include "Engine.h"
#include "Files.h"
#include "Flotsam.h"
#include "GameData.h"
#include "GameWindow.h"
#include "Government.h"
#include "Minable.h"
#include "Outfit.h"
#include "OutfitterPanel.h"
#include "PilotProfile.h"
#include "Planet.h"
#include "PlayerInfo.h"
#include "PluginManager.h"
#include "Preferences.h"
#include "Random.h"
#include "Set.h"
#include "Ship.h"
#include "System.h"
#include "UI.h"
#include "Visual.h"
#include "Weapon.h"
#include "image/SpriteLoadManager.h"
#include "shader/BatchDrawList.h"

#include <GL/glew.h>
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

using std::filesystem::path;

namespace {
void Require(bool good, const std::string &why)
{
	if(!good)
		throw std::runtime_error(why);
}

path frames;
bool graphics = false;

void Frame(Engine &engine, const std::string &name)
{
	if(!graphics)
		return;
	// Engine ya preparó y dibuja listas reales de rocas, naves, flotsam,
	// proyectiles y efectos. Se cambia solo el encuadre de inspección.
	auto &draw = engine.draw[engine.currentCalcBuffer];
	auto &batch = engine.batchDraw[engine.currentCalcBuffer];
	glClearColor(.027f, .045f, .07f, 1);
	glClear(GL_COLOR_BUFFER_BIT);
	draw.Draw();
	batch.Draw();
	int w = GameWindow::DrawWidth(), h = GameWindow::DrawHeight();
	if(w <= 0 || h <= 0)
		throw std::runtime_error("El framebuffer no tiene dimensiones");
	std::vector<unsigned char> buffer(static_cast<size_t>(w) * h * 3);
	glPixelStorei(GL_PACK_ALIGNMENT, 1);
	glReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE, buffer.data());
	std::ofstream image(frames / (name + ".ppm"), std::ios::binary);
	image << "P6\n" << w << ' ' << h << "\n255\n";
	for(int y = h; y-- > 0;)
		image.write(reinterpret_cast<const char *>(buffer.data() + 3ULL * w * y), 3LL*w);
	Require(image.good(), "No se pudo escribir " + name);
	std::cout << "FRAME," << name << ',' << engine.step << ',' << engine.zoom.base << ',' << w << ',' << h << '\n';
}

void Tick(Engine &engine, const Command &command = Command{})
{
	engine.GiveCommand(command);
	++engine.step;
	engine.CalculateStep();
	// En el juego Engine::Step avanza la cámara en el hilo principal.
	// El banco sin MainPanel debe seguirla para conservar el desenfoque real.
	if(graphics)
		if(const auto *ship = engine.player.Flagship())
			engine.camera.MoveTo(ship->Center(), engine.hyperspacePercentage);
}

std::shared_ptr<Ship> ShipOf(PlayerInfo &player, const System &system, const std::string &id)
{
	const Ship *model = GameData::Ships().Find(id);
	Require(model && model->IsValid(), "Nave no válida: " + id);
	auto ship = std::make_shared<Ship>(*model);
	ship->SetGovernment(GameData::PlayerGovernment());
	ship->SetSystem(&system);
	ship->SetPlanet(nullptr);
	ship->Place({}, {}, Angle(0.), false);
	ship->Recharge();
	player.CaptureShip(ship);
	player.UpdateCargoCapacities();
	Require(player.Flagship() == ship.get() && ship->Cargo().Size() > 0, "Nave insignia o bodega no disponible");
	return ship;
}

void Swap(Ship &ship, const Outfit *prior, const Outfit *next)
{
	if(prior)
		Require(ship.AddOutfit(prior, -1) == -1, "No se pudo retirar el útil del puerto real");
	if(next)
	{
		Require(ship.AddOutfit(next, 1) == 1, "No se pudo equipar el útil");
		Require(std::any_of(ship.Weapons().begin(), ship.Weapons().end(),
				[next](const Hardpoint &port) { return port.GetOutfit() == next; }),
			"El útil no se instaló en el puerto");
	}
}

struct CargoCount {
	int piles = 0;
	int remaining = 0;
};

CargoCount Floating(const Engine &engine, const Outfit *ore)
{
	CargoCount result;
	for(const auto &pile : engine.flotsam)
		if(pile->OutfitType() == ore)
		{
			++result.piles;
			result.remaining += std::max(0, pile->Count());
		}
	return result;
}

std::shared_ptr<Flotsam> Nearest(const Engine &engine, const Ship &ship, const Outfit *ore)
{
	std::shared_ptr<Flotsam> next;
	double distance = 1.e20;
	for(const auto &pile : engine.flotsam)
		if(pile->OutfitType() == ore && pile->Count() > 0 && pile->Position().Distance(ship.Position()) < distance)
		{
			next = pile;
			distance = pile->Position().Distance(ship.Position());
		}
	return next;
}

// Posición inicial controlada. La locomoción de la recogida se deja al motor.
void StartNear(Engine &engine, Ship &ship, const Point &point, const Point &offset)
{
	ship.Place(point + offset, {}, Angle(-offset), false);
	engine.camera.SnapTo(ship.Position(), true);
}

Command Approach(Engine &engine, const Ship &ship, const Flotsam &pile)
{
	Command ai;
	engine.ai.PickUp(ship, ai, pile);
	Command input;
	if(ai.Turn() < -.1)
		input |= Command::LEFT;
	else if(ai.Turn() > .1)
		input |= Command::RIGHT;
	if(ai.Has(Command::FORWARD))
		input |= Command::FORWARD;
	return input;
}

void Collect(Engine &engine, Ship &ship, const Outfit *ore, int limit)
{
	for(int tick = 0; tick < limit; ++tick)
	{
		const auto target = Nearest(engine, ship, ore);
		if(!target)
			return;
		Tick(engine, Approach(engine, ship, *target));
	}
}

void Mineral(const System &system, uint64_t seed, bool cylon, bool tractor)
{
	Random::Seed(seed);
	PlayerInfo player;
	player.SetSystem(system);
	const std::string id = cylon ? "BSG Prospecting Skiff" : "BSG Colonial Ore Miner";
	auto ship = ShipOf(player, system, id);
	const auto *colonial = GameData::Outfits().Find("BC col Mining Laser Turret");
	const auto *miner = cylon ? GameData::Outfits().Find("BC cyl Mining Laser Turret") : colonial;
	const auto *remos = GameData::Outfits().Find("BSG Industrial Torreta tractora de estiba Remos");
	Require(colonial && miner && remos, "Falta equipo minero");
	// La Prospector de fábrica también monta el Colonial. Sustituye solo el
	// equipo en su puerto real por el homólogo Cylon para esta prueba.
	if(cylon)
		Swap(*ship, colonial, miner);
	Engine engine(player);
	engine.zoom.base = 1.45;
	engine.zoom.modifier = 1.;
	engine.ships.push_back(ship);
	const std::string prefix = std::string(cylon ? "cylon" : "colonial") + "-" + std::to_string(seed)
		+ (tractor ? "-remos-" : "-manual-");
	int totalShootingTicks = 0;

	for(int run = 0; run < 3; ++run)
	{
		const auto oreKey = run == 0 ? "Silicon" : (run == 1 ? "Iron" : "Platinum");
		const auto veinKey = run == 0 ? "silicon" : (run == 1 ? "iron" : "platinum");
		const auto *templateOre = GameData::Minables().Find(veinKey);
		const auto *ore = GameData::Outfits().Find(oreKey);
		Require(templateOre && ore, "Falta un recurso de la veta");
		WeightedList<double> belt;
		belt.emplace_back(1, 1000.);
		engine.flotsam.clear(); // Aislamiento entre vetas. Ya se contabilizó el remanente anterior.
		engine.asteroids.Add(templateOre, 1, 0., belt);
		Require(engine.asteroids.Minables().size() == 1, "La máscara de la veta real no está cargada");
		const auto rock = engine.asteroids.Minables().front();
		const Point spawn = rock->Position();
		StartNear(engine, *ship, spawn, Point(0., rock->Radius()+52.));
		ship->SetTargetAsteroid(rock);
		const auto label = prefix + std::to_string(run+1) + '-';
		Tick(engine);
		Frame(engine, label + "00-veta");
		const double hull = rock->levels.hull;
		double last = hull, applied = 0.;
		int impacts = 0, first = 0, elapsed = 0, shots = 0;
		double powerBefore = ship->levels.energy, lowest = powerBefore;
		double heatBefore = ship->levels.heat, highest = heatBefore;
		while(!engine.asteroids.Minables().empty() && elapsed < 3200)
		{
			Tick(engine, Command::PRIMARY);
			++elapsed;
			shots += std::count_if(engine.projectiles.begin(), engine.projectiles.end(),
				[miner](const auto &projectile) { return &projectile.GetWeapon() == miner->GetWeapon().get(); });
			if(last > rock->levels.hull)
			{
				applied += last - rock->levels.hull;
				++impacts;
				last = rock->levels.hull;
				if(!first)
				{
					first = elapsed;
					Frame(engine, label + "01-impacto");
				}
			}
			lowest = std::min(lowest, ship->levels.energy);
			highest = std::max(highest, ship->levels.heat);
		}
		totalShootingTicks += elapsed;
		Require(shots >= impacts && impacts > 0 && engine.asteroids.Minables().empty(), "Veta sin destruir: " + label);
		if(run == 2)
			Require(elapsed >= 1800, "La prueba de platino duró menos de 30 segundos simulados");
		Frame(engine, label + "02-rotura");
		const auto made = Floating(engine, ore);
		auto target = Nearest(engine, *ship, ore);
		Require(target && made.piles > 0 && made.remaining > 0, "La veta no generó mineral: " + label);
		const int before = ship->Cargo().Get(ore);
		const int used = ship->Cargo().Used();
		int pickupStart = engine.step;
		int fullPickup = 0;
		double farPull = 0., nearPull = 0., reengaged = 0.;
		if(tractor && run == 0)
		{
			Swap(*ship, miner, remos);
			StartNear(engine, *ship, target->Position(), Point(-390., 117.));
			const double farDistance = ship->Position().Distance(target->Position());
			const double naturalSpeed = target->Velocity().Length();
			Tick(engine);
			farPull = farDistance - ship->Position().Distance(target->Position());
			Require(std::abs(farPull) <= naturalSpeed+.03,
				"Fuerza tractora apreciable fuera de alcance");
			StartNear(engine, *ship, target->Position(), Point(-82., 47.));
			const int filler = ship->Cargo().Free();
			Require(ship->Cargo().Add("Food", filler) == filler && ship->Cargo().Free() == 0, "No se llenó la bodega");
			for(int tick = 0; tick < 18; ++tick)
				Tick(engine);
			StartNear(engine, *ship, target->Position(), Point(1., 2.));
			Tick(engine);
			fullPickup = ship->Cargo().Get(ore)-before;
			Require(fullPickup == 0 && ship->Cargo().Remove("Food", filler) == filler, "Bodega llena duplicó mineral");
			StartNear(engine, *ship, target->Position(), Point(-82., 47.));
			Frame(engine, label + "03-bultos");
			const double near = ship->Position().Distance(target->Position());
			pickupStart = engine.step;
			for(int tick = 0; tick < 9; ++tick)
				Tick(engine);
			nearPull = near - ship->Position().Distance(target->Position());
			Require(nearPull > 3., "Remos no atrajo el mineral desalineado");
			// Pérdida de alcance controlada, seguida por reenganche del mismo bulto.
			StartNear(engine, *ship, target->Position(), Point(-365., -138.));
			Tick(engine);
			StartNear(engine, *ship, target->Position(), Point(-72., 43.));
			const double retry = ship->Position().Distance(target->Position());
			for(int tick = 0; tick < 9; ++tick)
				Tick(engine);
			reengaged = retry - ship->Position().Distance(target->Position());
			Require(reengaged > 3., "Remos no reenganchó");
			for(int tick = 0; tick < 360 && ship->Cargo().Get(ore) == before; ++tick)
				Tick(engine);
			Require(ship->Cargo().Get(ore)>before, "Remos atrajo pero no recogió");
			Frame(engine, label + "04-bodega");
			Collect(engine, *ship, ore, 420);
			Swap(*ship, remos, miner);
		}
		else
		{
			// Control sin Remos con el mismo paso de bodega llena y reanudación.
			if(run == 0)
			{
				StartNear(engine, *ship, target->Position(), Point(-82., 47.));
				const int filler = ship->Cargo().Free();
				Require(ship->Cargo().Add("Food", filler) == filler, "No se llenó la bodega de control");
				for(int tick = 0; tick < 18; ++tick)
					Tick(engine);
				StartNear(engine, *ship, target->Position(), Point(1., 2.));
				Tick(engine);
				fullPickup = ship->Cargo().Get(ore)-before;
				Require(fullPickup == 0 && ship->Cargo().Remove("Food", filler) == filler, "Recogida imposible en control");
				StartNear(engine, *ship, target->Position(), Point(-82., 47.));
			}
			Frame(engine, label + "03-bultos");
			pickupStart = engine.step;
			Collect(engine, *ship, ore, 580);
			Frame(engine, label + "04-bodega");
		}
		const auto remaining = Floating(engine, ore);
		const int picked = ship->Cargo().Get(ore)-before;
		Require(picked > 0 && picked+remaining.remaining == made.remaining, "Falló la contabilidad de " + label);
		std::cout << "MINA," << seed << ',' << id << ',' << miner->TrueName() << ',' << tractor << ',' << run+1
			<< ',' << ore->TrueName() << ',' << hull << ',' << elapsed << ',' << first << ',' << shots
			<< ',' << impacts << ',' << applied
			<< ',' << made.piles << ',' << made.remaining << ',' << picked << ',' << remaining.remaining
			<< ',' << used << ',' << ship->Cargo().Used() << ',' << powerBefore << ',' << lowest
			<< ',' << heatBefore << ',' << highest << ',' << shots * miner->GetWeapon()->FiringEnergy()
			<< ',' << shots * miner->GetWeapon()->FiringHeat() << ',' << engine.step-pickupStart
			<< ',' << fullPickup << ',' << farPull << ',' << nearPull << ',' << reengaged << '\n';
	}
	Require(totalShootingTicks >= 1800, "No se alcanzaron 30 segundos de extracción");
	std::cout << "MINA_OK," << seed << ',' << cylon << ',' << tractor << ',' << totalShootingTicks << '\n';
}

struct Case {
	std::string tag;
	std::string ship;
	std::string outfit;
	std::string kind;
};

std::vector<Case> ReadCases(const char *file)
{
	std::vector<Case> cases;
	std::ifstream input(file);
	for(std::string line; std::getline(input, line);)
	{
		std::istringstream row(line);
		Case c;
		if(std::getline(row, c.tag, '\t') && std::getline(row, c.ship, '\t')
				&& std::getline(row, c.outfit, '\t') && std::getline(row, c.kind, '\t'))
			cases.push_back(std::move(c));
	}
	Require(!cases.empty(), "No hay casos de combate en " + std::string(file));
	return cases;
}

void Isolate(Ship &ship, const Outfit &outfit)
{
	std::vector<std::pair<const Outfit *, int>> weapons;
	for(const auto &pair : ship.Outfits())
		if(pair.first->GetWeapon() || pair.first->Category() == "Ammunition")
			weapons.push_back(pair);
	for(const auto &[weapon, count] : weapons)
		ship.AddOutfit(weapon, -count);
	Require(ship.Attributes().CanAdd(outfit, 1) != 0,
		outfit.TrueName() + " no cabe en " + ship.TrueModelName());
	Swap(ship, nullptr, &outfit);
	ship.Recharge();
}

int NewShots(const Engine &engine, const Weapon &weapon)
{
	return std::count_if(engine.projectiles.begin(), engine.projectiles.end(), [&weapon](const auto &p) {
		return &p.GetWeapon() == &weapon && p.distanceTraveled == 0.;
	});
}

struct CombatLog {
	int shots = 0;
	int collisions = 0;
	int firstShot = 0;
	int firstHit = 0;
	int lastShot = 0;
	int mine = 0;
};

void Combat(const System &system, const Case &c, int facing)
{
	Random::Seed(42);
	PlayerInfo player;
	player.SetSystem(system);
	auto ship = ShipOf(player, system, c.ship);
	const auto *outfit = GameData::Outfits().Find(c.outfit);
	Require(outfit && outfit->GetWeapon(), "Equipo sin arma: " + c.outfit);
	Isolate(*ship, *outfit);
	const Weapon &weapon = *outfit->GetWeapon();
	const Outfit *ammo = weapon.Ammo();
	const Outfit *other = nullptr;
	int loaded = 0;
	int opposite = 0;
	if(ammo)
	{
		const std::string &id = ammo->TrueName();
		for(const auto &[name, replacement] : {std::pair{"Shield", "Hull"}, std::pair{"Hull", "Shield"}})
		{
			auto pos = id.find(name);
			if(pos != std::string::npos)
			{
				std::string sibling = id;
				sibling.replace(pos, std::string(name).size(), replacement);
				other = GameData::Outfits().Find(sibling);
				Require(other, "Falta la munición homóloga");
				const auto *rack = GameData::Outfits().Find(sibling.substr(0, sibling.rfind(' ')) + " Magazine");
				if(rack && ship->Attributes().CanAdd(*rack, 1))
				{
					ship->AddOutfit(rack, 1);
					opposite = ship->AddOutfit(other, std::min(3, ship->Attributes().CanAdd(*other, 3)));
				}
				break;
			}
		}
		const int wanted = 2 * std::max(1, weapon.BurstCount()) * weapon.AmmoUsage();
		const int canLoad = ship->Attributes().CanAdd(*ammo, wanted);
		Require(canLoad >= weapon.BurstCount()*weapon.AmmoUsage(), "Capacidad de munición insuficiente");
		loaded = ship->AddOutfit(ammo, canLoad);
		player.ToggleAnySecondary(outfit);
	}
	Engine engine(player);
	engine.zoom.base = std::getenv("ARSENAL_ZOOM") ? std::stod(std::getenv("ARSENAL_ZOOM")) : 1.;
	engine.zoom.modifier = 1.;
	engine.ships.push_back(ship);
	// Coloca el blanco delante del puerto equipado a una distancia controlada.
	// Frente del casco y orientación de torreta se registran por separado.
	const auto port = std::find_if(ship->Weapons().begin(), ship->Weapons().end(),
		[outfit](const Hardpoint &mount) { return mount.GetOutfit() == outfit; });
	const Angle heading(static_cast<double>(facing));
	const Angle direction = heading + port->GetAngle() + Angle(port->IsTurret() ? 19. : 0.);
	double distance = std::clamp(weapon.Velocity()*weapon.Lifetime()*.57, 60., 135.);
	if(weapon.TractorBeam())
		distance = 105.;
	const Point anchor = heading.Rotate(port->GetPoint());
	ship->Place({}, heading.Unit()*.2, heading, false);
	engine.camera.SnapTo(ship->Position(), true);
	const std::string label = c.tag + "-" + std::to_string(facing) + "-";
	if(weapon.TractorBeam())
	{
		const auto *iron = GameData::Outfits().Find("Iron");
		auto pile = std::make_shared<Flotsam>(iron, 1);
		pile->position = anchor + direction.Unit()*distance;
		engine.flotsam.push_back(pile);
		Tick(engine);
		Frame(engine, label+"00-reposo");
		for(int i=0; i<250 && ship->Cargo().Get(iron)==0; ++i)
		{
			Tick(engine);
			if(i==15)
				Frame(engine, label+"01-giro");
		}
		Require(ship->Cargo().Get(iron)==1, "Remos no recogió la muestra");
		Frame(engine, label+"02-recogida");
		std::cout << "COMBATE_TRACTOR," << c.tag << ',' << facing << ',' << engine.step << '\n';
		return;
	}
	auto target = std::make_shared<Ship>(*GameData::Ships().Find("Arsenal Blanco de Ensayo"));
	target->SetSystem(&system);
	target->SetGovernment(GameData::Governments().Find("Pirate"));
	target->SetIsSpecial();
	target->Place(anchor + direction.Unit()*distance, {}, direction, false);
	target->Recharge();
	engine.ships.push_back(target);
	ship->SetTargetShip(target);
	Tick(engine);
	Frame(engine, label+"00-reposo");
	const double shield = target->levels.shields;
	const double hull = target->levels.hull;
	const double energy = ship->levels.energy;
	double energyMin = energy, heatMax = ship->levels.heat;
	const Command shoot = ammo ? Command::SECONDARY : Command::PRIMARY;
	CombatLog log;
	const int planned = ammo ? loaded / std::max(1, weapon.AmmoUsage()) : std::max(3, weapon.BurstCount());
	const int elapsed = static_cast<int>(std::ceil(weapon.Reload() * (planned+2))) + 1200;
	for(int tick=1; tick <= elapsed; ++tick)
	{
		Tick(engine, log.shots < planned ? shoot : Command{});
		int fresh = NewShots(engine, weapon);
		log.shots += fresh;
		if(fresh)
		{
			log.lastShot = tick;
			if(!log.firstShot)
			{
				log.firstShot = tick;
				Frame(engine, label+"01-disparo");
			}
		}
		log.collisions += std::count_if(engine.projectiles.begin(), engine.projectiles.end(), [&weapon](const auto &p) {
			return &p.GetWeapon() == &weapon && p.IsDead()
				&& (p.death == Projectile::DeathType::COLLISION || p.death == Projectile::DeathType::EXPLOSION);
		});
		if(!log.firstHit && (target->levels.shields < shield || target->levels.hull < hull))
		{
			log.firstHit = tick;
			Frame(engine, label+"02-impacto");
		}
		energyMin = std::min(energyMin, ship->levels.energy);
		heatMax = std::max(heatMax, ship->levels.heat);
		if(log.shots >= planned && tick > log.lastShot+weapon.Lifetime()+12)
			break;
	}
	Require(log.shots == planned && log.firstHit && log.collisions > 0,
		"No completó disparos/impacto: " + c.outfit + " (" + std::to_string(log.shots) + "/" +
		std::to_string(planned) + ", impactos " + std::to_string(log.collisions) + ")");
	const int left = ammo ? ship->OutfitCount(ammo) : 0;
	const int otherLeft = other ? ship->OutfitCount(other) : 0;
	int dry = 0, replenished = 0;
	if(ammo)
	{
		Require(loaded-left == log.shots*weapon.AmmoUsage() && otherLeft==opposite && !left,
			"Consumo de munición inesperado");
		// Hardpoint acumula Reload() en cada disparo de una misma ráfaga.
		const int recovery = static_cast<int>(std::ceil(
			std::max(weapon.Reload()*weapon.BurstCount(), weapon.BurstReload()))) + 8;
		for(int tick=0; tick<recovery; ++tick)
		{
			Tick(engine, shoot);
			dry += NewShots(engine, weapon);
		}
		Require(!dry && !ship->OutfitCount(ammo), "Disparó con el cargador vacío");
		Frame(engine, label+"03-recarga");
		const int restock = ship->Attributes().CanAdd(*ammo, weapon.AmmoUsage());
		Require(ship->AddOutfit(ammo, restock) == weapon.AmmoUsage(), "No admitió reabastecimiento");
		if(!player.SelectedSecondaryWeapons().contains(outfit))
			player.ToggleAnySecondary(outfit);
		for(int tick=0; tick<recovery && !replenished; ++tick)
		{
			Tick(engine, shoot);
			replenished += NewShots(engine, weapon);
		}
		Require(replenished == 1 && !ship->OutfitCount(ammo), "No disparó tras reabastecer: " +
			std::to_string(replenished) + " disparos, " + std::to_string(ship->OutfitCount(ammo)) +
			" munición, seleccionado " + std::to_string(player.SelectedSecondaryWeapons().contains(outfit)) +
			", energía " + std::to_string(ship->levels.energy) + ", disponible " + std::to_string(port->IsReady()));
		Frame(engine, label+"04-reabastecido");
	}
	else
		Frame(engine, label+"03-recarga");
	std::cout << "COMBATE," << c.tag << ',' << c.ship << ',' << c.outfit << ',' << facing << ','
		<< port->GetAngle().Degrees() << ',' << log.shots << ',' << log.collisions << ','
		<< log.firstShot << ',' << log.firstHit << ',' << shield-target->levels.shields << ','
		<< hull-target->levels.hull << ',' << (ammo ? ammo->TrueName() : "") << ',' << loaded << ','
		<< left << ',' << (other ? other->TrueName() : "") << ',' << opposite << ',' << otherLeft << ','
		<< dry << ',' << replenished << ',' << energy << ',' << energyMin << ',' << heatMax << '\n';
}

const Planet &StockAt(const Outfit &outfit)
{
	const Planet *fixture = nullptr;
	for(const auto &[name, planet] : GameData::Planets())
		if(planet.IsValid() && planet.GetSystem() && planet.HasOutfitter()
				&& planet.OutfitterStock().Has(&outfit))
		{
			if(name != "Arsenal Puerto de Ensayo")
				return planet;
			fixture = &planet;
		}
	if(fixture)
		return *fixture;
	throw std::runtime_error("Sin oferta en un planeta: " + outfit.TrueName());
}

void ShopMove(OutfitterPanel &shop, Ship &ship, const Outfit &outfit,
	OutfitterPanel::OutfitLocation from, OutfitterPanel::OutfitLocation to)
{
	shop.playerShip = &ship;
	shop.playerShips = {&ship};
	shop.selectedOutfit = &outfit;
	auto result = shop.MoveOutfit(from, to, "trasladar");
	Require(static_cast<bool>(result), outfit.TrueName() + ": " + result.Message());
}

void Dock(PlayerInfo &player, const Planet &planet)
{
	player.SetSystem(*planet.GetSystem());
	player.SetPlanet(&planet);
	for(const auto &ship : player.Ships())
	{
		ship->SetSystem(planet.GetSystem());
		ship->SetPlanet(&planet);
	}
	player.UpdateCargoCapacities();
}

void TestStore(const char *filename)
{
	using At = OutfitterPanel::OutfitLocation;
	PlayerInfo player;
	player.New(GameData::StartOptions().front(), PilotProfile::GetProfile("Arsenal auditoria"));
	player.SetName("Arsenal", "Auditoria");
	player.ships.clear();
	player.flagship.reset();
	player.Accounts().AddCredits(1000000000);
	auto addShip = [&player](const std::string &model, const std::string &name) {
		const auto *design = GameData::Ships().Find(model);
		Require(design && design->IsValid(), "Casco de tienda inexistente: " + model);
		auto ship = std::make_shared<Ship>(*design);
		ship->SetGivenName(name);
		ship->SetGovernment(GameData::PlayerGovernment());
		player.CaptureShip(ship);
		std::vector<std::pair<const Outfit *, int>> armed;
		for(const auto &[outfit, count] : ship->Outfits())
			if(outfit->GetWeapon() || outfit->Category() == "Ammunition")
				armed.emplace_back(outfit, count);
		for(const auto &[outfit, count] : armed)
			ship->AddOutfit(outfit, -count);
		return ship;
	};
	auto miner = addShip("BSG Colonial Ore Miner", "Minera de ensayo");
	auto sibling = addShip("BSG Colonial Ore Miner", "Escolta de ensayo");
	auto capital = addShip("Colonial Jotunn", "Capital de ensayo");
	const auto *mining = GameData::Outfits().Find("BC col Mining Laser Turret");
	const auto *remos = GameData::Outfits().Find("BSG Industrial Torreta tractora de estiba Remos");
	const auto *iron = GameData::Outfits().Find("Iron");
	const std::vector<std::pair<Ship *, std::string>> items = {
		{capital.get(), "Saber Medium Cannon Battery"},
		{capital.get(), "Talon Heavy Cannon Battery"},
		{capital.get(), "Saber-P Medium Cannon Battery"},
		{capital.get(), "Colonial HD-M50 Thunderbolt Battery (Shield)"},
		{capital.get(), "Colonial HD-M50 Thunderbolt Battery (Hull)"},
		{capital.get(), "BSG Medium Shield Magazine"},
		{capital.get(), "BSG Medium Hull Magazine"},
		{capital.get(), "BSG Medium Shield Warhead"},
		{capital.get(), "BSG Medium Hull Warhead"},
		{miner.get(), "R2Dual Laser Turret"},
		{miner.get(), mining->TrueName()},
		{sibling.get(), "BC cyl Mining Laser Turret"},
		{sibling.get(), remos->TrueName()}
	};
	for(const auto &[ship, id] : items)
	{
		const Outfit *outfit = GameData::Outfits().Find(id);
		Require(outfit, "Equipo no encontrado: " + id);
		const Planet &planet = StockAt(*outfit);
		Dock(player, planet);
		for(const auto &license : outfit->Licenses())
			player.AddLicense(license);
		OutfitterPanel shop(player, planet.OutfitterStock());
		const auto before = player.Accounts().Credits();
		const int count = ship->OutfitCount(outfit);
		ShopMove(shop, *ship, *outfit, At::Shop, At::Ship);
		const auto cost = before-player.Accounts().Credits();
		Require(cost > 0 && ship->OutfitCount(outfit) == count+1, "Compra sin cargo o instalación: " + id);
		ShopMove(shop, *ship, *outfit, At::Ship, At::Shop);
		const auto refund = player.Accounts().Credits() - (before-cost);
		Require(refund > 0 && refund <= cost && ship->OutfitCount(outfit) == count, "Reembolso inválido: " + id);
		if(outfit == mining || outfit == remos || id.find("Medium ") == 4
				|| id == "Colonial HD-M50 Thunderbolt Battery (Shield)")
			ShopMove(shop, *ship, *outfit, At::Shop, At::Ship);
		std::cout << "TIENDA," << id << ',' << planet.TrueName() << ',' << ship->TrueModelName()
			<< ',' << outfit->Cost() << ',' << cost << ',' << refund << ',' << outfit->Licenses().size()
			<< ',' << ship->OutfitCount(outfit) << '\n';
	}
	const auto *ammo = GameData::Outfits().Find("BSG Medium Shield Warhead");
	Require(capital->OutfitCount(ammo) == 1, "Falta la munición comprada");
	const Planet &planet = StockAt(*mining);
	Dock(player, planet);
	OutfitterPanel shop(player, planet.OutfitterStock());
	ShopMove(shop, *sibling, *remos, At::Ship, At::Cargo);
	Require(!sibling->OutfitCount(remos) && player.Cargo().Get(remos) == 1, "Remos no llegó a bodega");
	ShopMove(shop, *capital, *remos, At::Cargo, At::Ship);
	Require(capital->OutfitCount(remos) == 1 && !player.Cargo().Get(remos), "Remos no llegó al otro casco");
	ShopMove(shop, *capital, *ammo, At::Ship, At::Cargo);
	Require(player.Cargo().Get(ammo) == 1 && !capital->OutfitCount(ammo), "Traslado de munición fallido");
	ShopMove(shop, *capital, *ammo, At::Cargo, At::Ship);
	Require(miner->Cargo().Add(iron, 3) == 3 && miner->Cargo().Transfer(iron, 2, sibling->Cargo()) == 2,
		"No se transfirió el mineral");
	player.PoolCargo();
	Require(player.Cargo().Get(iron) == 3 && player.Ships().size() == 3, "Inventario inesperado antes de guardar");
	player.Save(filename);
	std::cout << "TIENDA_GUARDADO,3,1,1,1,3\n";
}

void Reload(const char *filename, const System &field)
{
	PlayerInfo player;
	player.Load(filename, PilotProfile::GetProfile("Arsenal auditoria"));
	const auto *weapon = GameData::Outfits().Find("BC col Mining Laser Turret");
	const auto *remos = GameData::Outfits().Find("BSG Industrial Torreta tractora de estiba Remos");
	const auto *iron = GameData::Outfits().Find("Iron");
	const auto *ammo = GameData::Outfits().Find("BSG Medium Shield Warhead");
	auto ship = player.FlagshipPtr();
	Require(ship && ship->OutfitCount(weapon) == 1 && player.Ships().size() == 3
		&& player.Ships().back()->OutfitCount(remos) == 1 && player.Ships().back()->OutfitCount(ammo) == 1
		&& player.Cargo().Get(iron) == 3, "Estado tras reabrir distinto");
	UI ui;
	Require(player.TakeOff(ui, true), "No pudo despegar tras cargar");
	ship->Place({}, {}, Angle(0.), false);
	ship->SetSystem(&field);
	ship->SetPlanet(nullptr);
	player.SetSystem(field);
	Engine engine(player);
	engine.ships.push_back(ship);
	const auto *model = GameData::Minables().Find("iron");
	WeightedList<double> belt;
	belt.emplace_back(1, 1000.);
	engine.asteroids.Add(model, 1, 0., belt);
	const auto rock = engine.asteroids.Minables().front();
	StartNear(engine, *ship, rock->Position(), Point(0., rock->Radius()+52.));
	ship->SetTargetAsteroid(rock);
	const double before = rock->levels.hull;
	const auto &gun = *weapon->GetWeapon();
	int shots = 0;
	for(int i = 0; i < 90 && rock->levels.hull >= before; ++i)
	{
		Tick(engine, Command::PRIMARY);
		shots += NewShots(engine, gun);
	}
	Require(shots && rock->levels.hull < before, "El equipo de la partida no dañó la veta tras despegar");
	std::cout << "TIENDA_REABIERTA," << player.Ships().size() << ',' << shots << ',' << before-rock->levels.hull << '\n';
}

}

int main(int, char *argv[])
{
	try
	{
		Files::Init(argv);
		Preferences::Load();
		PluginManager::LoadSettings();
		graphics = std::getenv("ARSENAL_CAPTURAS") != nullptr;
		if(graphics)
		{
			frames = std::getenv("ARSENAL_CAPTURAS");
			std::filesystem::create_directories(frames);
		}
		TaskQueue::SetWorkerThreadCount(2);
		TaskQueue queue;
		PlayerInfo loader;
		auto future = GameData::BeginLoad(queue, loader, false, false, !graphics);
		Require(GameWindow::Init(!graphics), "No se pudo crear la ventana del motor");
		if(graphics)
		{
			std::cout << "GL," << glGetString(GL_RENDERER) << ',' << glGetString(GL_VERSION) << '\n';
			GameData::LoadShaders();
		}
		future.get();
		while(SpriteLoadManager::Progress() < 1.)
		{
			queue.ProcessSyncTasks();
			std::this_thread::yield();
		}
		queue.ProcessSyncTasks();
		GameData::FinishLoading();
		const auto *system = GameData::Systems().Find("Arsenal Campo de Ensayo");
		Require(system, "Activa el complemento local de prueba");
		std::cout << std::fixed << std::setprecision(5) << std::unitbuf;
		if(const char *save = std::getenv("ARSENAL_TIENDA"))
			TestStore(save);
		else if(const char *save = std::getenv("ARSENAL_RECARGAR"))
			Reload(save, *system);
		else if(const char *matrix = std::getenv("ARSENAL_COMBATE"))
		{
			unsigned failures = 0;
			for(const auto &c : ReadCases(matrix))
				for(int facing : {0, 90, 180, 270, 45})
					try
					{
						Combat(*system, c, facing);
					}
					catch(const std::exception &error)
					{
						++failures;
						std::cout << "COMBATE_ERROR," << c.tag << ',' << c.outfit << ',' << facing << ',' << error.what() << '\n';
					}
			std::cout << "COMBATE_TOTAL_FALLOS," << failures << '\n';
			if(failures)
			{
				GameWindow::Quit();
				return 1;
			}
		}
		else
		{
			const char *sample = std::getenv("ARSENAL_SEMILLA");
			for(unsigned seed : {42u, 43u, 44u})
				if(!sample || seed == std::stoul(sample))
					for(bool cylon : {false, true})
						for(bool tractor : {false, true})
							Mineral(*system, seed, cylon, tractor);
		}
		GameWindow::Quit();
	}
	catch(const std::exception &error)
	{
		std::cerr << error.what() << '\n';
		return 1;
	}
}
