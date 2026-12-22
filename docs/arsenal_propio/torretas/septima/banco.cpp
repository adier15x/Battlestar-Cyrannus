// Catálogos de las series 07 y 08. Enlazar contra los objetos de Endless Sky 0.11.4.
#define main auditoria_anterior
#include "../../auditoria/motor.cpp"
#undef main
#include "image/MaskManager.h"
#include "Sale.h"
#include <SDL2/SDL.h>

namespace {
void Captura(const std::string &nombre, int x, int y, int w, int h)
{
	const int ancho = GameWindow::DrawWidth(), alto = GameWindow::DrawHeight();
	Require(x >= 0 && y >= 0 && x+w <= ancho && y+h <= alto, "Recorte fuera del panel");
	std::vector<unsigned char> pixels(3*w*h);
	glPixelStorei(GL_PACK_ALIGNMENT, 1);
	glReadPixels(x, alto-y-h, w, h, GL_RGB, GL_UNSIGNED_BYTE, pixels.data());
	std::ofstream out(frames/(nombre + ".ppm"), std::ios::binary);
	out << "P6\n" << w << ' ' << h << "\n255\n";
	for(int i=h; i-- > 0;)
		out.write(reinterpret_cast<const char *>(pixels.data()+3*i*w), 3*w);
	Require(out.good(), "Error de captura");
}

void TiendaGrupo(const System &system, const std::vector<const Outfit *> &lote, int pagina)
{
	PlayerInfo player;
	player.New(GameData::StartOptions().front(), PilotProfile::GetProfile("Estudio"));
	player.SetName("Ensayo", "Visual");
	player.ships.clear();
	player.flagship.reset();
	player.Accounts().AddCredits(1000000);
	player.SetSystem(system);
	player.SetPlanet(nullptr);
	ShipOf(player, system, "Colonial Halberd");
	Dock(player, *GameData::Planets().Find("Arsenal Puerto de Ensayo"));
	Sale<Outfit> stock;
	stock.insert(lote.begin(), lote.end());
	UI ui;
	auto *shop = new OutfitterPanel(player, stock);
	ui.Push(shop);
	ui.StepAll();
	shop->showInstalled = false;
	shop->selectedOutfit = lote.front();
	glClearColor(0, 0, 0, 1);
	ui.DrawAll();
	Captura("tienda" + std::to_string(pagina),0,0,GameWindow::DrawWidth(),GameWindow::DrawHeight());
	for(const auto *item : lote)
		std::cout << "FICHA," << pagina << ',' << item->TrueName() << '\n';
}

// Vista de fábrica con todos los puertos, antes de aislar el primer ejemplar.
void Flota(const System &system, const Outfit &item, const std::string &hull, int count)
{
	Random::Seed(42);
	PlayerInfo player;
	player.SetSystem(system);
	auto ship = ShipOf(player, system, hull);
	Engine engine(player);
	engine.zoom.base = engine.zoom.modifier = 1.;
	engine.ships.push_back(ship);
	engine.camera.SnapTo(ship->Position(), true);
	Tick(engine);
	glClearColor(.027f,.045f,.07f,1);
	glClear(GL_COLOR_BUFFER_BIT);
	engine.draw[engine.currentCalcBuffer].Draw();
	engine.batchDraw[engine.currentCalcBuffer].Draw();
	int n=0;
	for(const auto &port : ship->Weapons())
		if(port.GetOutfit()==&item)
		{
			const Point p = ship->Position()+ship->Facing().Rotate(port.GetPoint())-engine.camera.Center();
			std::cout<<"PUERTO,"<<hull<<','<<p.X()<<','<<p.Y()<<'\n';
			++n;
		}
	Require(n==count, "Puertos de fábrica incorrectos en "+hull);
	Captura("flota"+std::to_string(count),260,0,800,800);
	const auto &weapon=*item.GetWeapon();
	int shots=0;
	double maxEnergy=0.;
	for(int i=0; i<90; ++i)
	{
		Tick(engine,Command::PRIMARY);
		shots+=NewShots(engine,weapon);
		maxEnergy=std::max(maxEnergy,ship->levels.energy);
	}
	std::cout<<"FABRICA,"<<hull<<','<<shots<<','<<maxEnergy<<','<<weapon.FiringEnergy()<<'\n';

}

void Ensayo(const System &system, const Outfit &item, const std::string &hull, int angle, const std::string &key)
{
	Random::Seed(42);
	PlayerInfo player;
	player.SetSystem(system);
	auto ship = ShipOf(player, system, hull);
	Isolate(*ship,item);
	// Solo el ejemplar aislado del banco recibe una batería de prueba.
	if(key.starts_with("undertow-") && (hull=="Undertow Husk" || hull=="Undertow Maw"))
	{
		const Outfit *battery=GameData::Outfits().Find("LP036a Battery Pack");
		Require(battery && ship->AddOutfit(battery,1)==1, "Batería de ensayo");
		ship->Recharge();
	}
	auto &ports = ship->Weapons();
	auto it = std::find_if(ports.begin(),ports.end(),[&](const auto &p){return p.GetOutfit()==&item;});
	Require(it != ports.end(), "Puerto");
	auto &weapon = *item.GetWeapon();
	auto *ammo = weapon.Ammo();
	int rounds = ammo ? weapon.AmmoUsage() : 0;
	if(ammo)
	{
		Require(ship->Attributes().CanAdd(*ammo,rounds)==rounds && ship->AddOutfit(ammo,rounds)==rounds,"Carga");
		player.ToggleAnySecondary(&item);
	}
	const auto heading = Angle(double(angle)) - it->GetAngle();
	auto anchor = it->GetPoint();
	double near = 1.e4;
	for(const auto &p:ports)
		if(&p!=&*it && p.IsTurret())
			near = std::min(near,anchor.Distance(p.GetPoint()));
	ship->Place({}, {}, heading, false);
	Engine engine(player);
	engine.zoom.base = engine.zoom.modifier = 1.;
	engine.ships.push_back(ship);
	engine.camera.SnapTo(ship->Position(),true);
	const bool visual = it->IsTurret();
	auto center = [&] {return ship->Position()+ship->Facing().Rotate(anchor)-engine.camera.Center();};
	auto aim = [&] {return ship->Facing()+it->GetAngle();};
	auto frame = [&](const std::string &phase)
	{
		if(!visual)
			return;
		glClearColor(.027f,.045f,.07f,1);
		glClear(GL_COLOR_BUFFER_BIT);
		engine.draw[engine.currentCalcBuffer].Draw();
		engine.batchDraw[engine.currentCalcBuffer].Draw();
		Captura(key+"-"+phase,660+std::lround(center().X())-96,400+std::lround(center().Y())-96,192,192);
	};
	Tick(engine);
	const auto origin=center();
	frame("reposo");
	const auto direction = Angle(angle + (visual ? 29. : 0.));
	const Point targetPos = heading.Rotate(anchor) + direction.Unit()*(weapon.TractorBeam()?105.:165.);
	if(weapon.TractorBeam())
	{
		auto pile=std::make_shared<Flotsam>(GameData::Outfits().Find("Iron"),1);
		pile->position = targetPos;
		engine.flotsam.push_back(pile);
	}
	else
	{
		auto target = std::make_shared<Ship>(*GameData::Ships().Find("Arsenal Blanco de Ensayo"));
		target->SetGovernment(GameData::Governments().Find("Pirate"));
		target->SetSystem(&system);
		target->SetIsSpecial();
		target->Place(targetPos,{},direction,false);
		target->Recharge();
		engine.ships.push_back(target);
		ship->SetTargetShip(target);
	}
	double giro=0., error=0.;
	int accion=0;
	for(int tick=1; tick<=350; ++tick)
	{
		Tick(engine, (visual && !giro) || weapon.TractorBeam() ? Command{} :
			ammo ? Command::SECONDARY : Command::PRIMARY);
		Require(center().Distance(origin)<.001,"Deriva del pivote");
		double delta=std::abs((aim()-Angle(double(angle))).Degrees());
		if(visual && !giro && delta>=8.)
		{
			giro=delta;
			frame("giro");
		}
		if(weapon.TractorBeam())
		{
			if(giro && !accion && delta>=16.)
			{
				accion=tick;
				frame("uso");
			}
			if(ship->Cargo().Get(GameData::Outfits().Find("Iron"))!=1)
				continue;
		}
		else
		{
			if(!NewShots(engine,weapon))
				continue;
			accion=tick;
			const Point muzzle = center()+engine.camera.Center()+aim().Rotate(weapon.HardpointOffset());
			for(const auto &p : engine.projectiles)
				if(&p.GetWeapon()==&weapon && p.distanceTraveled==0.)
					error=std::max(error,muzzle.Distance(p.Position()+.5*ship->Velocity()));
			Require(error<.001,"Desfase de boca");
			Require(!ammo || !ship->OutfitCount(ammo),"Consumo inesperado");
			frame("uso");
			Tick(engine);
		}
		Require(accion && (!visual || giro),"Falta giro o activación");
		frame("salida");
		std::cout<<"CASO,"<<key<<','<<hull<<','<<item.TrueName()<<','<<angle<<','<<origin.X()<<','
			<<origin.Y()<<','<<giro<<','<<accion<<','<<engine.step<<','<<near<<','<<error<<','
			<<(ammo?ammo->TrueName():"")<<','<<rounds<<','<<ship->Cargo().Get(GameData::Outfits().Find("Iron"))<<'\n';
		return;
	}
	throw std::runtime_error("Sin uso, giro "+std::to_string(giro));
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
		auto resize = [](int w, int h) {
			SDL_SetWindowSize(SDL_GL_GetCurrentWindow(),w,h);
			SDL_PumpEvents();
			GameWindow::AdjustViewport();
			GameWindow::Step();
			Require(GameWindow::DrawWidth()==w && GameWindow::DrawHeight()==h,"Tamaño inesperado");
		};
		resize(1880,1110);
		std::ifstream file(std::getenv("TORRETAS_TSV"));
		std::vector<const Outfit *> lote;
		std::vector<std::pair<std::string,const Outfit *>> armas;
		int pagina=0;
		std::string anterior;
		for(std::string row; std::getline(file,row); )
		{
			std::istringstream line(row);
			std::string group,id,key;
			std::getline(line,group,'\t');
			std::getline(line,id,'\t');
			std::getline(line,key);
			if(!lote.empty() && (group!=anterior || lote.size()==14))
			{
				TiendaGrupo(*system,lote,++pagina);
				lote.clear();
			}
			anterior=group;
			auto *item=GameData::Outfits().Find(id);
			Require(item,"ID desconocido "+id);
			lote.push_back(item);
			if(item->GetWeapon())
				armas.emplace_back(key,item);
		}
		Require(!lote.empty(),"Falta catálogo");
		TiendaGrupo(*system,lote,++pagina);
		resize(1320,800);
		armas.emplace_back("control",GameData::Outfits().Find("Proton Turret"));
		int failures=0;
		for(const auto &[key,item] : armas)
		{
			const auto &id=item->TrueName();
			bool turret = item->Get("turret mounts") < 0.;
			std::vector<std::string> ships;
			if(item->GetWeapon()->TractorBeam())
				ships={"BSG Colonial Ore Miner","BSG Prospecting Skiff"};
			else if(key=="impulsos")
				ships={"Colonial Rhino"};
			else if(key=="fase")
				ships={"Cylon Marauder"};
			else if(key=="undertow")
			{
				ships={"Colonial Halberd","Colonial Glaive","Undertow Husk","Undertow Maw","Undertow Eclipse"};
				for(int i=2; i<=4; ++i)
					Flota(*system, *item, ships[i], 2*(i-1));
			}
			else if(turret)
			{
				ships={"Colonial Halberd","Colonial Glaive"};
				if(id.find("Cylon")!=std::string::npos || id.find("cyl ")!=std::string::npos)
					ships.push_back("Cylon Jormung");
			}
			else
				ships={"Colonial Minerva"};
			for(size_t i=0;i<ships.size();++i)
				for(int angle : {0,90,180,270,45})
					try
					{
						Ensayo(*system,*item,ships[i],angle,key+"-"+std::to_string(i)+"-"+std::to_string(angle));
					}
					catch(const std::exception &err)
					{
						++failures;
						std::cerr<<"FALLO,"<<id<<','<<ships[i]<<','<<angle<<','<<err.what()<<'\n';
						break;
					}
		}
		GameWindow::Quit();
		Require(!failures,"Casos fallidos: "+std::to_string(failures));
		return 0;
	}
	catch(const std::exception &err)
	{
		std::cerr<<err.what()<<'\n';
		return 1;
	}
}
