// Banco de combate sin interfaz para Endless Sky 0.11.4. Solo esta unidad
// necesita -fno-access-control para avanzar el motor de forma síncrona.
#include "DistanceMap.h"
#include "UI.h"
#include "CargoHold.h"
#include "Mission.h"
#include "Planet.h"
#include "Outfit.h"
#include "DataFile.h"
#include "Engine.h"
#include "Files.h"
#include "GameData.h"
#include "GameWindow.h"
#include "Government.h"
#include "Personality.h"
#include "PlayerInfo.h"
#include "PluginManager.h"
#include "Preferences.h"
#include "Random.h"
#include "Set.h"
#include "Ship.h"
#include "System.h"
#include "image/SpriteLoadManager.h"
#include "image/MaskManager.h"
#include <iostream>
#include <sstream>
#include <thread>

using namespace std;

struct Unit {
	char role;
	shared_ptr<Ship> ship;
};

void Fight(const System &system, const string &line)
{
	istringstream fields(line);
	string id, hull, spec;
	getline(fields, id, '\t');
	getline(fields, hull, '\t');
	string seed;
	getline(fields, seed, '\t');
	Random::Seed(stoul(seed));
	PlayerInfo player;
	player.SetSystem(system);
	Engine engine(player);
	vector<Unit> units;
	int count[2] = {};
	while(getline(fields, spec, '\t'))
	{
		char role = spec.at(0);
		bool red = role == 'E' || role == 'B' || role == 'R';
		string name = spec.substr(1);
		auto model = GameData::Ships().Find(name);
		if(!model || !model->IsValid())
			throw runtime_error("Modelo desconocido: " + name);
		auto ship = make_shared<Ship>(*model);
		ship->SetGovernment(GameData::Governments().Find(red ? "Banco Rojo" : "Banco Azul"));
		ship->SetIsSpecial();
		ship->SetSystem(&system);
		ship->SetPlanet(nullptr);
		// Disposición simétrica con separación lateral y dispersión por semilla.
		int index = count[red]++;
		double x = (red ? 1 : -1) * (350. + 160. * Random::Real());
		double y = ((index%2 ? 1 : -1) * ((index+1)/2)) * 210. + 80. * (Random::Real() - .5);
		ship->Place(Point(x,y), {}, Angle(red ? -90. : 90.), false);
		ship->Recharge();
		// La IA procura dejar intactos los blancos de abordaje.
		istringstream personality(role == 'C' ? "personality timid staying" : "personality heroic staying disables");
		DataFile file(personality);
		Personality behavior;
		behavior.Load(*file.begin());
		ship->SetPersonality(behavior);
		if(role == 'D')
			ship->Disable();
		engine.ships.push_back(ship);
		units.push_back({role, ship});
	}
	if(!count[1] || units.front().role != 'P')
		throw runtime_error("Combate incompleto: " + id);
	string result = "limite";
	for(int i=0; i<5400; ++i)
	{
		++engine.step;
		engine.CalculateUnpaused(nullptr, &system);
		engine.ai.UpdateEvents(engine.eventQueue);
		engine.eventQueue.clear();
		bool active = false, lost = false, destroyed = false;
		for(const auto &[role, ship] : units)
		{
			if(role == 'E' || role == 'B')
				active |= !ship->IsDisabled() && !ship->IsDestroyed();
			if(role == 'B')
				destroyed |= ship->IsDestroyed();
			if(role == 'S' || role == 'C' || role == 'D')
				lost |= ship->IsDestroyed();
		}
		if(lost)
			result = "perdida";
		else if(destroyed)
			result = "blanco destruido";
		else if(units[0].ship->IsDisabled() || units[0].ship->IsDestroyed())
			result = "insignia";
		else if(!active)
			result = "ventaja";
		else
			continue;
		break;
	}
	cout << id << '\t' << hull << '\t' << seed << '\t' << result << '\t' << engine.step << endl;
}

// Un punto de control prepara una escala sin forzar el resultado de CanOffer ni CanAccept.
void Check(PlayerInfo &p, const string &line)
{
	istringstream input(line.substr(1));
	string id, hull, item, flag;
	getline(input,id,'\t');
	getline(input,hull,'\t');
	getline(input,item,'\t');
	const auto *m = GameData::Missions().Find(id);
	const auto *model = GameData::Ships().Find(hull);
	if(!m || !m->source || !m->source->GetSystem() || !model || !model->IsValid())
		throw runtime_error("Escala sin modelo o puerto fijo: " + id + " / " + hull);
	p.flagship.reset();
	p.ships.clear();
	p.Cargo().Clear();
	p.SetSystem(*m->source->GetSystem());
	p.SetPlanet(m->source);
	auto ship = make_shared<Ship>(*model);
	ship->SetGovernment(GameData::PlayerGovernment());
	ship->SetSystem(p.GetSystem());
	ship->SetPlanet(p.GetPlanet());
	ship->Recharge();
	p.CaptureShip(ship);
	// Las tres naves de ensayo se entregan con las ranuras ocupadas.
	if(hull == "Colonial Vanir")
	{
		if(ship->AddOutfit(GameData::Outfits().Find("BSG Colonial DRADIS Pasivo"), -1) != -1)
			throw runtime_error("No se pudo retirar el DRADIS de referencia");
	}
	if(hull == "Colonial Vanir" || !item.empty())
		if(ship->AddOutfit(GameData::Outfits().Find("Heavy Anti-Missile Turret"), -1) != -1)
			throw runtime_error("No se pudo liberar espacio en " + hull);
	p.UpdateCargoCapacities();
	if(!item.empty())
	{
		bool cargo = item.front() == '@';
		const Outfit *sensor = GameData::Outfits().Find(cargo ? item.substr(1) : item);
		if(!sensor || (cargo ? !p.Cargo().Add(sensor)
			: !ship->Attributes().CanAdd(*sensor) || !ship->AddOutfit(sensor, 1)))
			throw runtime_error("No se pudo instalar " + item);
	}
	p.UpdateCargoCapacities();
	while(getline(input,flag,'\t'))
	{
		auto pos = flag.find('=');
		p.Conditions().Set(flag.substr(0,pos),stoll(flag.substr(pos+1)));
	}
	cout << id << '\t' << hull << '\t' << item << '\t' << m->CanOffer(p) << '\t' << m->CanAccept(p)
		<< '\t' << m->HasSpace(p) << '\t' << m->toOffer.Test() << '\t' << m->toAccept.Test() << endl;
}

// Reproduce el contrato con la IA de navegación del motor. Solo se simulan
// los saltos de la insignia, el contacto de abordaje y el ataque en el caso de pérdida.
void Salvage(PlayerInfo &p, const string &side, Mission::Trigger ending)
{
	const bool colonial = side == "Colonial";
	const string key = colonial ? "colonial" : "cylon";
	const string id = "BSG " + side + " Salvage Tow";
	auto check = [&](bool ok, const string &reason) {
		if(!ok)
			throw runtime_error(id + " / " + reason);
	};
	const auto *job = GameData::Missions().Find(id);
	check(job && job->source, "Falta el encargo");
	const auto *home = job->source->GetSystem();
	const auto *belt = GameData::Systems().Find("Ragnar Belt");
	p.flagship.reset();
	p.ships.clear();
	p.SetSystem(*home);
	p.SetPlanet(job->source);
	auto ship = make_shared<Ship>(*GameData::Ships().Find(colonial ? "Colonial Aesir" : "Cylon Fenrir"));
	ship->SetGovernment(GameData::PlayerGovernment());
	ship->SetSystem(home);
	ship->SetPlanet(job->source);
	ship->Recharge();
	p.CaptureShip(ship);
	p.UpdateCargoCapacities();
	const string logistics = "bsg logistics " + key;
	const string deployed = "bsg wing " + key + " deployed";
	p.Conditions().Set(logistics + " enrolled", 1);
	p.Conditions().Set(logistics + " tow cooldown", 0);
	const auto credits = p.Accounts().Credits();
	const auto *government = GameData::Governments().Find("BSG " + side);
	// El abordaje de una nave hostil no genera el evento de asistencia.
	government->SetReputation(-1);
	check(!job->CanOffer(p) && !job->CanAccept(p), "Se ofrece un rescate hostil");
	government->SetReputation(20);
	check(job->CanOffer(p) && job->CanAccept(p), "No se ofrece el contrato");
	Mission m = job->Instantiate(p);
	check(!m.IsFailed() && m.Do(Mission::ACCEPT, p), "No se pudo aceptar");
	check(p.Conditions().Get(deployed) && !m.CanComplete(p), "Estado inicial");
	UI ui;
	Engine engine(p);
	engine.Place(m.NPCs(), p.FlagshipPtr());
	shared_ptr<Ship> tug;
	for(const auto &s : engine.ships)
		if(s->TrueModelName() == "BSG Harbor Tug")
			tug = s;
	check(tug && tug->GetSystem() == belt, "El remolcador no aparece en Ragnar al despegar");
	check(tug->GetParent() == ship && !tug->GetPersonality().IsStaying(), "No puede seguir a la insignia");
	engine.ships.remove_if([&](const auto &s) { return s != tug; });
	ship->SetPlanet(nullptr);
	p.SetPlanet(nullptr);
	auto jump = [&](const System *system) {
		ship->SetSystem(system);
		p.SetSystem(*system);
		m.Do(ShipEvent(ship, ship, ShipEvent::JUMP), p, ui);
	};
	auto advance = [&]() {
		engine.ai.Step(engine.activeCommands);
		tug->Move(engine.visuals, engine.flotsam);
	};
	tug->Place({}, {}, Angle(), false);
	for(int i = 0; i < 900; ++i)
		advance();
	check(tug->GetSystem() == belt && tug->IsDisabled(), "Abandonó el punto de encuentro");
	jump(belt);
	check(!m.IsSatisfied(p), "Falta exigir la asistencia");
	if(ending == Mission::FAIL)
	{
		m.Do(ShipEvent(ship, tug, ShipEvent::DESTROY), p, ui);
		check(m.IsFailed(), "No se registró la pérdida");
	}
	else if(ending == Mission::COMPLETE)
	{
		ship->SetTargetShip(tug);
		ship->hasBoarded = true;
		check(ship->Board(false, true) == tug && !tug->IsDisabled(), "No se pudo reparar el remolcador");
		m.Do(ShipEvent(ship, tug, ShipEvent::ASSIST), p, ui);
		check(m.IsSatisfied(p) && !m.CanComplete(p), "Se exige el regreso tras reparar");
		auto route = DistanceMap(belt).Plan(*home);
		check(!route.empty(), "Sin ruta de vuelta");
		for(auto it = route.rbegin(); it != route.rend(); ++it)
		{
			jump(*it);
			check(!m.IsSatisfied(p), "Se permite dejar el remolcador atrás");
			for(int i = 0; i < 3600 && tug->GetSystem() != *it; ++i)
				advance();
			check(tug->GetSystem() == *it, "El remolcador no llega a " + (*it)->TrueName());
		}
		p.SetPlanet(job->source);
		ship->SetPlanet(job->source);
		check(m.CanComplete(p), "No se puede entregar en Wayfarer");
	}
	check(m.Do(ending, p), "No se pudo cerrar");
	check(!p.Conditions().Get(deployed) && !p.Conditions().Get(id + ": active"), "Escuadrilla ocupada");
	check(p.Accounts().Credits() - credits == (ending == Mission::COMPLETE ? 100000 : 0), "Pago incorrecto");
	p.SetSystem(*home);
	p.SetPlanet(job->source);
	ship->SetSystem(home);
	ship->SetPlanet(job->source);
	check(!job->CanOffer(p) && !job->CanAccept(p) && p.Conditions().Get(logistics + " tow cooldown"),
		"Sin espera entre contratos");
	check(p.Conditions().Get("scheduled event: BSG Logistics Reset " + logistics + " tow") == 7,
		"Falta el evento de reapertura");
	p.Conditions().Set(logistics + " tow cooldown", 0);
	check(job->CanOffer(p) && job->CanAccept(p), "Contrato bloqueado tras levantar la espera");
	cout << id << " " << (ending == Mission::COMPLETE ? "regreso" : ending == Mission::FAIL ? "pérdida" : "abandono")
		<< " OK" << endl;
}


void Exchange(PlayerInfo &p, const string &side, const string &name, Mission::Trigger ending)
{
	const string key = side == "Colonial" ? "colonial" : "cylon";
	const string id = "BSG " + side + " Custody Exchange " + name;
	const string logistics = "bsg logistics " + key;
	string pilot = name;
	pilot.front() = tolower(pilot.front());
	const string wing = "bsg wing " + key + " " + pilot;
	auto check = [&](bool ok, const string &reason) {
		if(!ok)
			throw runtime_error(id + " / " + reason);
	};
	const auto *job = GameData::Missions().Find(id);
	check(job && job->source, "Falta el encargo");
	auto &flags = p.Conditions();
	flags.Set(logistics + " enrolled", 1);
	flags.Set(logistics + " exchange " + pilot + " cooldown", 0);
	flags.Set(logistics + " prisoners", 1);
	if(name != "Personnel")
	{
		flags.Set(wing + " missing", 1);
		flags.Set(wing + " custody verified", 1);
	}
	auto ship = p.FlagshipPtr();
	p.SetSystem(*job->source->GetSystem());
	p.SetPlanet(job->source);
	ship->SetSystem(p.GetSystem());
	ship->SetPlanet(p.GetPlanet());
	const auto credits = p.Accounts().Credits();
	check(job->CanOffer(p) && job->CanAccept(p), "No se ofrece el intercambio");
	Mission m = job->Instantiate(p);
	check(!m.IsFailed() && m.Do(Mission::ACCEPT, p), "No se pudo aceptar");
	check(!flags.Get(logistics + " prisoners") && flags.Get(logistics + " custody busy"),
		"No se reservó al prisionero");
	UI ui;
	const auto &cutter = m.NPCs().front().Ships().front();
	check(cutter->GivenName() == "Transporte sanitario Accord", "Objetivo incorrecto");
	p.SetSystem(*cutter->GetSystem());
	ship->SetSystem(p.GetSystem());
	p.SetPlanet(GameData::Planets().Find("Armistice Station"));
	check(!m.CanComplete(p), "Se permite cobrar sin escanear");
	if(ending == Mission::FAIL)
	{
		m.Do(ShipEvent(ship, cutter, ShipEvent::DESTROY), p, ui);
		check(m.IsFailed(), "No se registró la pérdida");
	}
	if(ending == Mission::COMPLETE)
	{
		m.Do(ShipEvent(ship, cutter, ShipEvent::SCAN_CARGO), p, ui);
		check(m.CanComplete(p), "No se puede entregar tras escanear");
	}
	check(m.Do(ending, p), "No se pudo cerrar");
	const bool success = ending == Mission::COMPLETE;
	check(!flags.Get(logistics + " custody busy") && flags.Get(logistics + " prisoners") == !success,
		"Saldo de prisioneros incorrecto");
	check(p.Accounts().Credits() - credits == (success ? 60000 : 0), "Pago incorrecto");
	if(name != "Personnel")
		check(flags.Get(wing + " missing") == !success && flags.Get(wing + " recovering") == success,
			"Estado del piloto incorrecto");
	else
		check(flags.Get(logistics + " personnel returned") == (success ? 2 : 0), "Tripulantes incorrectos");
	cout << id << " " << (success ? "entrega" : ending == Mission::FAIL ? "pérdida" : "abandono") << " OK" << endl;
}


int main(int, char **argv)
{
	try
	{
		Files::Init(argv);
		Preferences::Load();
		PluginManager::LoadSettings();
		TaskQueue::SetWorkerThreadCount(2);
		TaskQueue queue;
		PlayerInfo loader;
		auto ready = GameData::BeginLoad(queue, loader, false, false, true);
		if(!GameWindow::Init(true))
			throw runtime_error("Fallo al iniciar el motor");
		ready.get();
		while(SpriteLoadManager::Progress() < 1.)
		{
			queue.ProcessSyncTasks();
			this_thread::yield();
		}
		queue.ProcessSyncTasks();
		GameData::FinishLoading();
		GameData::GetMaskManager().ScaleMasks();
		auto field = GameData::Systems().Find("Campo de dificultad");
		if(!field || !field->IsValid())
			throw runtime_error("Falta el campo de prueba");
		loader.RegisterDerivedConditions();
		loader.date = Date(16,11,3013);
		loader.Accounts().AddCredits(3100000);
		for(auto name : {"BSG Colonial", "BSG Cylon"})
			GameData::Governments().Find(name)->SetReputation(20);
		string line;
		while(getline(cin, line))
			if(line == "salvamento")
			{
				for(string side : {"Colonial", "Cylon"})
				{
					for(auto ending : {Mission::ABORT, Mission::FAIL, Mission::COMPLETE})
						Salvage(loader, side, ending);
					// La última escolta regresó a Wayfarer. Se equipa para los intercambios.
					auto ship = loader.FlagshipPtr();
					const auto *scanner = GameData::Outfits().Find("Cargo Scanner");
					if(ship->AddOutfit(GameData::Outfits().Find("Heavy Anti-Missile Turret"), -1) != -1
						|| !ship->Attributes().CanAdd(*scanner) || !ship->AddOutfit(scanner, 1))
						throw runtime_error("No se pudo instalar el escáner de carga");
					const vector<string> pilots = side == "Colonial"
						? vector<string>{"Personnel", "Kestrel", "Patch", "Glass", "Match"}
						: vector<string>{"Personnel", "Vector", "Murmur", "Facet", "Ember"};
					for(const auto &pilot : pilots)
						for(auto ending : {Mission::ABORT, Mission::FAIL, Mission::COMPLETE})
							Exchange(loader, side, pilot, ending);
				}
			}
			else if(line.starts_with("?"))
				Check(loader, line);
			else
				Fight(*field, line);
		GameWindow::Quit();
	}
	catch(const exception &e)
	{
		cerr << e.what() << endl;
		return 1;
	}
}
