// Banco de combate sin interfaz para Endless Sky 0.11.4. Solo esta unidad
// necesita -fno-access-control para avanzar el motor de forma síncrona.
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
			if(line.starts_with("?"))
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
