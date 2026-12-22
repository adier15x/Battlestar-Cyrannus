// Compilar como unidad de prueba en lugar de main.cpp, con -fno-access-control.
// Reutiliza las operaciones de la auditoría sin alterar su punto de entrada.
#define main auditoria_anterior
#include "../auditoria/motor.cpp"
#undef main
#include "image/MaskManager.h"
#include <SDL2/SDL.h>

namespace {
const std::string falcon = "Falcon Medium Cannon Battery";
const std::string honey = "Honey Badger Industrial Heavy Cannon Battery";
const std::string jugulator = "Jugulator Heavy Cannon Battery";
const std::string proton = "Proton Turret";
const std::string halberd = "Colonial Halberd";
const std::string glaive = "Colonial Glaive";

struct Catalogo {
	std::vector<std::string> tienda;
	std::vector<std::string> cylon;
	std::string minera;
	std::size_t indiceControl = 0;
	bool xl = false;
};

Catalogo Seleccion()
{
	const auto *archivo = std::getenv("TORRETAS_TSV");
	if(!archivo || !*archivo)
		return {{falcon, jugulator, honey, "Falcon-P Medium Cannon Battery",
			"Jugulator-P Heavy Cannon Battery"}, {jugulator}, honey, 3};

	Catalogo serie;
	std::ifstream entrada(archivo);
	for(std::string linea; std::getline(entrada, linea); )
	{
		auto tab = linea.find('\t');
		Require(tab != std::string::npos, "Fila sin familia");
		auto grupo = linea.substr(0, tab);
		auto id = linea.substr(tab + 1);
		Require(GameData::Outfits().Find(id), "ID de prueba desconocido " + id);
		serie.tienda.push_back(id);
		if(grupo == "mineria")
			serie.minera = id;
		if(grupo == "cylon" || grupo == "mineria")
			serie.cylon.push_back(id);
	}
	Require(!serie.tienda.empty(), "Catálogo vacío");
	serie.xl = GameData::Outfits().Find(serie.tienda.front())->Get("bsg xl ordnance mounts") < 0.;
	if(serie.xl)
		for(const auto &id : serie.tienda)
			Require(GameData::Outfits().Find(id)->Get("bsg xl ordnance mounts") < 0.,
				"Se esperaba una batería XL");
	else if(serie.minera.empty())
		for(const auto &id : serie.tienda)
			Require(GameData::Outfits().Find(id)->Get("bsg heavy ordnance mounts") < 0.
				|| GameData::Outfits().Find(id)->Get("bsg medium ordnance mounts") < 0.,
				"Se esperaba un lanzador mediano o pesado");
	serie.indiceControl = serie.tienda.size();
	return serie;
}

void Tienda(const System &system, const Catalogo &serie)
{
	PlayerInfo player;
	player.New(GameData::StartOptions().front(), PilotProfile::GetProfile("Estudio"));
	player.SetName("Prueba", "Visual");
	player.ships.clear();
	player.flagship.reset();
	player.Accounts().AddCredits(1000000);
	player.SetSystem(system);
	player.SetPlanet(nullptr);
	ShipOf(player, system, serie.xl ? "Colonial Battlestar" : serie.minera.empty() ? "Colonial Aesir" : halberd);
	const auto &planet = *GameData::Planets().Find("Arsenal Puerto de Ensayo");
	Dock(player, planet);
	UI ui;
	auto *shop = new OutfitterPanel(player, planet.OutfitterStock());
	ui.Push(shop);
	ui.StepAll();
	shop->showInstalled = false;
	int n = 0;
	for(const auto &id : serie.tienda)
	{
		shop->selectedOutfit = GameData::Outfits().Find(id);
		glClearColor(0, 0, 0, 1);
		ui.DrawAll();
		const int w = GameWindow::DrawWidth(), h = GameWindow::DrawHeight();
		std::vector<unsigned char> pixels(3 * w * h);
		glPixelStorei(GL_PACK_ALIGNMENT, 1);
		glReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE, pixels.data());
		std::ofstream image(frames / ("tienda" + std::to_string(++n) + ".ppm"), std::ios::binary);
		image << "P6\n" << w << ' ' << h << "\n255\n";
		for(int y = h; y-- > 0;)
			image.write(reinterpret_cast<const char *>(pixels.data() + 3ULL * w * y), 3LL*w);
		Require(image.good(), "Error en captura de tienda");
	}
}

void Vuelo(const System &system, const std::string &hull, const std::string &id, int rumbo)
{
	Random::Seed(42);
	PlayerInfo player;
	player.SetSystem(system);
	auto ship = ShipOf(player, system, hull);
	auto *outfit = GameData::Outfits().Find(id);
	Isolate(*ship, *outfit);
	const auto &weapon = *outfit->GetWeapon();
	const Outfit *ammo = weapon.Ammo();
	const int burst = outfit->Get("bsg xl ordnance mounts") < 0. ? weapon.BurstCount() : 1;
	const int rounds = burst * weapon.AmmoUsage();
	if(ammo)
	{
		Require(rounds > 0 && ship->Attributes().CanAdd(*ammo, rounds) == rounds,
			"Sin capacidad para " + ammo->TrueName());
		Require(ship->AddOutfit(ammo, rounds) == rounds, "No se pudo cargar " + id);
		player.ToggleAnySecondary(outfit);
	}
	auto &ports = ship->Weapons();
	auto it = std::find_if(ports.begin(), ports.end(), [&](auto &p) { return p.GetOutfit() == outfit; });
	auto anchor = it->GetPoint();
	double separation = 10000.;
	for(auto &p : ports)
		if(&p != &*it && p.IsTurret())
			separation = std::min(separation, anchor.Distance(p.GetPoint()));
	const Angle heading = Angle(double(rumbo)) - it->GetAngle();
	ship->Place({}, {}, heading, false);
	Engine engine(player);
	engine.zoom.base = 1.;
	engine.zoom.modifier = 1.;
	engine.ships.push_back(ship);
	engine.camera.SnapTo(ship->Position(), true);
	const auto label = hull + "-" + id + "-" + std::to_string(rumbo);
	auto trace = [&](const std::string &phase) {
		const Point center = ship->Position() + ship->Facing().Rotate(anchor) - engine.camera.Center();
		std::cout << "PUERTO," << label << ',' << phase << ',' << engine.step << ',' << center.X()
			<< ',' << center.Y() << ',' << (ship->Facing()+it->GetAngle()).Degrees() << ',' << separation << '\n';
		Frame(engine, label + "-" + phase);
	};
	Tick(engine);
	trace("reposo");
	auto target = std::make_shared<Ship>(*GameData::Ships().Find("Arsenal Blanco de Ensayo"));
	target->SetGovernment(GameData::Governments().Find("Pirate"));
	target->SetSystem(&system);
	target->SetIsSpecial();
	target->Place(heading.Rotate(anchor) + Angle(rumbo + 38.).Unit()*(burst > 1 ? 520. : 130.), {}, Angle(), false);
	target->Recharge();
	engine.ships.push_back(target);
	ship->SetTargetShip(target);
	bool moved = false;
	int fired = 0;
	for(int i = 0; i < 160; ++i)
	{
		// El lanzador guiado puede disparar antes de girar. Esperar al giro real.
		Tick(engine, ammo ? (moved ? Command::SECONDARY : Command{}) : Command::PRIMARY);
		if(!moved && std::abs((ship->Facing()+it->GetAngle()-Angle(double(rumbo))).Degrees()) >= 10. && !NewShots(engine, weapon))
		{
			trace("giro");
			moved = true;
		}
		if(moved && NewShots(engine, weapon))
		{
			++fired;
			const Point muzzle = ship->Position() + ship->Facing().Rotate(anchor)
				+ (ship->Facing()+it->GetAngle()).Rotate(weapon.HardpointOffset());
			for(auto &p : engine.projectiles)
				if(&p.GetWeapon() == &weapon && p.distanceTraveled == 0.)
				{
					double error = muzzle.Distance(p.Position() + .5 * ship->Velocity());
					if(burst > 1)
						std::cout << "SALVA," << label << ',' << fired << ',' << engine.step << ','
							<< ship->OutfitCount(ammo) << ',' << error << '\n';
					if(fired == 1)
						std::cout << "BOCA," << label << ',' << error << '\n';
					Require(error < .001, "Desfase de boca");
				}
			if(ammo)
			{
				Require(ship->OutfitCount(ammo) == rounds - fired * weapon.AmmoUsage(),
					"Consumo inesperado en " + label);
				if(fired == burst)
					std::cout << "CARGA," << label << ',' << ammo->TrueName() << ',' << rounds << ",0\n";
			}
			if(fired == 1)
			{
				trace("disparo");
				Tick(engine);
				trace("salida");
			}
			if(fired < burst)
				continue;
			return;
		}
	}
	throw std::runtime_error("Sin giro o disparo " + label);
}

void Extraccion(const System &system, const std::string &minera)
{
	Random::Seed(42);
	PlayerInfo player;
	player.SetSystem(system);
	auto ship = ShipOf(player, system, halberd);
	Isolate(*ship, *GameData::Outfits().Find(minera));
	Engine engine(player);
	engine.zoom.base = 1.;
	engine.zoom.modifier = 1.;
	engine.ships.push_back(ship);
	WeightedList<double> belt;
	belt.emplace_back(1, 1000.);
	const auto *ore = GameData::Outfits().Find("Iron");
	engine.asteroids.Add(GameData::Minables().Find("iron"), 1, 0., belt);
	auto rock = engine.asteroids.Minables().front();
	StartNear(engine, *ship, rock->Position(), Point(0., 190.));
	ship->SetTargetAsteroid(rock);
	int generated = 0;
	for(int i = 0; i < 1100; ++i)
	{
		Command input;
		if(!engine.asteroids.Minables().empty())
			input = Command::PRIMARY;
		else if(auto target = Nearest(engine, *ship, ore))
			input = Approach(engine, *ship, *target);
		Tick(engine, input);
		const auto cargo = ship->Cargo().Get(ore);
		const auto piles = Floating(engine, ore);
		generated = std::max(generated, piles.remaining + cargo);
		std::cout << "MINA," << engine.step << ',' << rock->levels.hull << ',' << piles.piles
			<< ',' << piles.remaining << ',' << cargo << '\n';
		Frame(engine, "mina" + std::to_string(10000 + i));
		if(cargo)
		{
			Require(cargo + piles.remaining == generated, "Balance de mineral");
			return;
		}
	}
	throw std::runtime_error("No se completó la extracción");
}
}

int main(int, char **argv)
{
	try
	{
		Files::Init(argv);
		Preferences::Load();
		PluginManager::LoadSettings();
		graphics = true;
		frames = std::getenv("ARSENAL_CAPTURAS");
		std::filesystem::create_directories(frames);
		TaskQueue::SetWorkerThreadCount(2);
		TaskQueue queue;
		PlayerInfo loader;
		auto future = GameData::BeginLoad(queue, loader, false, false, false);
		Require(GameWindow::Init(false), "OpenGL");
		GameData::LoadSettings();
		GameData::LoadShaders();
		future.get();
		while(SpriteLoadManager::Progress() < 1.)
		{
			queue.ProcessSyncTasks();
			std::this_thread::yield();
		}
		queue.ProcessSyncTasks();
		GameData::FinishLoading();
		GameData::GetMaskManager().ScaleMasks();
		const auto *system = GameData::Systems().Find("Arsenal Campo de Ensayo");
		Require(system, "Falta campo.txt");
		std::cout << std::unitbuf << "GL," << glGetString(GL_RENDERER) << ',' << glGetString(GL_VERSION) << '\n';
		auto serie = Seleccion();
		// Reservar espacio para las dos categorías de la tienda de la cuarta serie.
		auto resize = [](int w, int h) {
			SDL_SetWindowSize(SDL_GL_GetCurrentWindow(), w, h);
			SDL_PumpEvents();
			GameWindow::AdjustViewport();
			GameWindow::Step();
			Require(GameWindow::DrawWidth() == w && GameWindow::DrawHeight() == h,
				"Resolución inesperada en el banco");
		};
		if(serie.tienda.size() > 10)
			resize(1880, 1110);
		Tienda(*system, serie);
		if(serie.tienda.size() > 10)
			resize(1320, 800);
		// Se conserva el orden del registro de vuelo de la primera serie.
		serie.tienda.insert(serie.tienda.begin() + serie.indiceControl, proton);
		// Los dos cascos de escolta carecen de puertos de munición pesada.
		std::vector<std::string> cascos = {halberd, glaive, "Cylon Jormung"};
		if(serie.xl)
			cascos = {"Colonial Battlestar", "Colonial Minerva", "Cylon Basestar"};
		else if(serie.minera.empty())
			cascos.insert(cascos.end(), {"Colonial Aesir", "Colonial Vanir"});
		for(const auto &hull : cascos)
			for(const auto &id : (hull == "Cylon Jormung" || hull == "Cylon Basestar") ? serie.cylon : serie.tienda)
			{
				if((hull == halberd || hull == glaive)
					&& GameData::Outfits().Find(id)->Get("bsg heavy ordnance mounts") < 0.)
					continue;
				for(int rumbo : {0, 90, 180, 270, 45})
					Vuelo(*system, hull, id, rumbo);
			}
		if(!serie.minera.empty())
			Extraccion(*system, serie.minera);
		GameWindow::Quit();
	}
	catch(const std::exception &e)
	{
		std::cerr << e.what() << '\n';
		return 1;
	}
}
