#include "CaptureOdds.h"
#include "CargoHold.h"
#include "CollisionSet.h"
#include "Command.h"
#include "DamageDealt.h"
#include "DamageProfile.h"
#include "DataFile.h"
#include "Files.h"
#include "Flotsam.h"
#include "GameData.h"
#include "Government.h"
#include "Outfit.h"
#include "PlayerInfo.h"
#include "PluginManager.h"
#include "Politics.h"
#include "Preferences.h"
#include "Projectile.h"
#include "Random.h"
#include "Set.h"
#include "Ship.h"
#include "ShipEvent.h"
#include "System.h"
#include "TaskQueue.h"
#include "Visual.h"
#include "Weapon.h"
#include "Weather.h"
#include "image/MaskManager.h"
#include "image/SpriteLoadManager.h"

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <list>
#include <memory>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

namespace {
using std::shared_ptr;
using std::string;

const System *location;
std::vector<Visual> visuals;
std::vector<Projectile> projectiles;
std::list<shared_ptr<Flotsam>> floating;

const string cerbero = "BSG Colonial Blindaje compuesto Cerbero";
const string itaca = "BSG Cylon Malla de contencion Itaca";
const string brasa = "BSG Colonial Supresor termico Brasa";
const string crisalida = "BSG Cylon Aislador termico Crisalida";
const string sutura = "BSG Cylon Membranas de estanqueidad Sutura";
const string fria = "BSG Cylon Blindaje de buses Malla Fria";
const string darsena = "BSG Industrial Bodega de doble fondo Darsena";
const string aduana = "BSG Industrial Espectrometro de manifiestos Aduana";
const string remos = "BSG Industrial Torreta tractora de estiba Remos";
const string argos = "BSG Colonial Bancada de servicio de cubierta Argos";
const string deck = "BSG Colonial Control de Cubierta";
const string ascua = "BSG Colonial Convertidor auxiliar Ascua";
const string aux = "BSG Colonial Auxiliary Power Module";
const string brecha = "BSG Cylon Equipo de brecha Centurion";
const string infanteria = "BSG Colonial Equipo de seguridad de la Infanteria Colonial";

void require(bool good, const string &message)
{
    if(!good)
        throw std::runtime_error(message);
}

void metric(const string &group, const string &configuration, const string &unit, double result)
{
    std::cout << group << ',' << configuration << ',' << unit << ',' << result << '\n';
}

const Outfit *outfit(const string &name)
{
    const auto *result = GameData::Outfits().Find(name);
    require(result && result->IsDefined(), "Outfit data missing: " + name);
    return result;
}

shared_ptr<Ship> factory(const string &name, Point position = {})
{
    const auto *definition = GameData::Ships().Find(name);
    require(definition && definition->IsValid(), "Ship data missing: " + name);
    auto ship = std::make_shared<Ship>(*definition);
    ship->SetGivenName(name);
    ship->SetIsSpecial();
    ship->SetSystem(location);
    ship->SetGovernment(GameData::PlayerGovernment());
    ship->Place(position, Point(), Angle(), false);
    ship->Recharge();
    return ship;
}

void equip(Ship &ship, const string &name, int count = 1)
{
    const auto *item = outfit(name);
    require(count < 0 || ship.Attributes().CanAdd(*item, count) == count,
        ship.GivenName() + " lacks capacity for " + name);
    auto entry = ship.Outfits().find(item);
    const int before = entry == ship.Outfits().end() ? 0 : entry->second;
    ship.AddOutfit(item, count);
    entry = ship.Outfits().find(item);
    const int after = entry == ship.Outfits().end() ? 0 : entry->second;
    require(after == before + count, "Outfit quantity did not change: " + name);
    ship.UpdateCaches();
    ship.Recharge();
}

void step(Ship &ship)
{
    ship.Fire(projectiles, visuals, nullptr);
    ship.Move(visuals, floating);
    projectiles.clear();
    visuals.clear();
}

Weapon pulse(const string &attributes)
{
    std::istringstream text("weapon\n" + attributes);
    DataFile file(text);
    Weapon result;
    result.Load(*file.begin());
    return result;
}

void hit(Ship &ship, const Weapon &weapon, double scale = 1.)
{
    ship.TakeDamage(visuals, DamageProfile(ship, Weather::ImpactInfo(weapon, ship.Position(), scale)).CalculateDamage(),
        nullptr);
    visuals.clear();
}

double ion(const Ship &ship) { return ship.AvailableResources().ionization; }
double burn(const Ship &ship) { return ship.AvailableResources().burning; }
double leak(const Ship &ship) { return ship.AvailableResources().leakage; }
double corrosion(const Ship &ship) { return ship.AvailableResources().corrosion; }
double scramble(const Ship &ship) { return ship.AvailableResources().scrambling; }

void compare_state(const string &label, const string &hull, const string &item, const Weapon &weapon,
    double (*level)(const Ship &), bool removes)
{
    auto base = factory(hull);
    auto fitted = factory(hull);
    equip(*fitted, item);
    const auto measure = [&](const string &name, Ship &ship) {
        hit(ship, weapon);
        const double initial = level(ship);
        require(initial >= 1., "Test pulse failed: " + label);
        int elapsed = 0;
        for(; elapsed < 3600 && level(ship) >= 1.; ++elapsed)
            step(ship);
        require(elapsed < 3600, "State did not clear: " + label);
        metric(label, name, "estado_inicial", initial);
        metric(label, name, "fotogramas_hasta_menos_de_1", elapsed);
        return std::pair(initial, elapsed);
    };
    const auto a = measure("fabrica", *base);
    const auto b = measure(item, *fitted);
    require(b.second < a.second && (removes ? std::abs(b.first - a.first) < 1e-7 : b.first < a.first),
        "State reduction did not match its stated role: " + label);
}

void states()
{
    const auto ionPulse = pulse("\tpiercing 1\n\t\"ion damage\" 40\n");
    const auto burnPulse = pulse("\tpiercing 1\n\t\"burn damage\" 30\n");
    const auto leakPulse = pulse("\tpiercing 1\n\t\"leak damage\" 30\n");
    const auto corrosionPulse = pulse("\tpiercing 1\n\t\"corrosion damage\" 30\n");
    const auto scramblePulse = pulse("\tpiercing 1\n\t\"scrambling damage\" 30\n");
    compare_state("ionizacion", "Cylon Spectre", itaca, ionPulse, ion, false);
    compare_state("quemadura-proteccion", "Colonial Glaive", brasa, burnPulse, burn, false);
    compare_state("quemadura-resistencia", "Cylon Spectre", crisalida, burnPulse, burn, true);
    compare_state("fuga", "Cylon Spectre", sutura, leakPulse, leak, false);
    compare_state("corrosion", "Cylon Spectre", sutura, corrosionPulse, corrosion, false);
    compare_state("interferencia-armas", "Cylon Spectre", fria, scramblePulse, scramble, false);
}

void boarding()
{
    auto attacker = factory("Star Barge");
    auto defender = factory("Star Barge");
    attacker->AddCrew(3 - attacker->Crew());
    defender->AddCrew(3 - defender->Crew());
    require(attacker->Crew() == 3 && defender->Crew() == 3, "Crew fixture was not filled");
    const auto measure = [&](const string &label) {
        CaptureOdds odds(*attacker, *defender);
        odds.Calculate();
        const auto p = odds.Odds(3, 3);
        metric("abordaje", label, "probabilidad_captura_pct", p * 100.);
        metric("abordaje", label, "potencia_ataque", odds.AttackerPower(3));
        metric("abordaje", label, "potencia_defensa", odds.DefenderPower(3));
        return p;
    };
    const auto none = measure("sin_equipo");
    equip(*attacker, brecha, 3);
    const auto offensive = measure("tres_equipos_ofensivos");
    equip(*attacker, brecha, 3);
    const auto surplus = measure("seis_equipos_para_tres_tripulantes");
    equip(*attacker, brecha, -6);
    equip(*defender, infanteria, 3);
    const auto defensive = measure("tres_equipos_defensivos");
    require(offensive > none && offensive == surplus && defensive < none, "Unexpected boarding odds");
}

void scan(PlayerInfo &player)
{
    auto target = factory("Star Barge", Point(150., 0.));
    step(*target);
    const auto inspect = [&](const string &item, double distance) {
        auto scanner = factory("Star Barge");
        equip(*scanner, item);
        step(*scanner);
        target->SetPosition(Point(distance, 0.));
        scanner->SetTargetShip(target);
        scanner->SetCommands(Command::SCAN);
        int count = 0;
        for(; count < 1800; ++count)
            if(scanner->Scan(player) & ShipEvent::SCAN_CARGO)
                break;
        const auto found = count < 1800 ? count + 1 : -1;
        metric("escaneo-" + std::to_string(static_cast<int>(distance)), item, "fotogramas_o_menos1", found);
        return found;
    };
    const auto closeBase = inspect("Cargo Scanner", 150.);
    const auto closeNew = inspect(aduana, 150.);
    const auto farBase = inspect("Cargo Scanner", 280.);
    const auto farNew = inspect(aduana, 280.);
    require(closeBase > 0 && closeNew > 0 && closeNew < closeBase && farBase > 0 && farNew < 0,
        "Cargo scanner comparison failed");

    Outfit sample;
    std::istringstream definition("outfit \"Carga de ensayo\"\n\tmass 1\n\tillegal 2000\n");
    DataFile file(definition);
    sample.Load(*file.begin(), &player.Conditions());
    player.SetSystem(*location);
    player.SetPlanet(nullptr);
    auto freighter = factory("Star Barge");
    player.CaptureShip(freighter);
    const auto *government = GameData::Governments().Find("Republic");
    const auto fine = [&](const string &label, int illegal) {
        freighter->Cargo().Remove(&sample, freighter->Cargo().Get(&sample));
        require(freighter->Cargo().Add(&sample, illegal) == illegal, "Test cargo did not fit");
        Politics inspection;
        inspection.ResetDaily();
        const auto result = inspection.Fine(player, government, ShipEvent::SCAN_CARGO, freighter.get(), 1.);
        const bool detected = !result.second.empty() || result.first;
        metric("contrabando-" + std::to_string(illegal), label, "multa_si_o_no", detected);
        return detected;
    };
    require(!fine("sin_revestimiento", 0) && fine("sin_revestimiento", 4), "Scan baseline failed");
    equip(*freighter, darsena);
    require(!fine("Darsena", 0) && !fine("Darsena", 1) && !fine("Darsena", 4) && fine("Darsena", 5),
        "Concealment threshold failed");
}

void salvage()
{
    const auto trial = [&](const string &item, double distance, bool full) {
        auto tug = factory("Accord Engineering Tender");
        for(const auto &name : {"Heavy Anti-Missile Turret", "Tractor Beam"})
        {
            const auto *stock = GameData::Outfits().Find(name);
            if(stock && tug->Outfits().contains(stock))
                equip(*tug, name, -1);
        }
        if(!item.empty())
            equip(*tug, item);
        if(full)
            tug->Cargo().Add("Food", tug->Cargo().Size());
        auto donor = factory("Star Barge", Point(distance, 0.));
        auto crate = std::make_shared<Flotsam>("Metal", 4);
        crate->Place(*donor, Point());
        bool firstPull = false;
        double spent = 0.;
        int t = 0;
        CollisionSet collisions(256u, 32u, CollisionType::SHIP);
        for(; t < 600 && crate->Count(); ++t)
        {
            step(*tug);
            crate->Move(visuals);
            collisions.Clear(t);
            collisions.Add(*tug);
            collisions.Finish();
            std::vector<Body *> nearby;
            collisions.Circle(crate->Position(), 5., nearby);
            if(!nearby.empty() && !tug->CannotAct(Ship::ActionType::PICKUP) && tug->CanPickUp(*crate))
            {
                crate->TransferTo(tug.get());
                continue;
            }
            const auto prior = tug->EnergyLevel();
            const auto pull = tug->FireTractorBeam(*crate, visuals);
            spent += prior - tug->EnergyLevel();
            firstPull |= pull.Length() > 0.;
            if(pull.Length())
            {
                crate->InTractorBeam();
                crate->SetVelocity(tug->Velocity() + pull);
            }
        }
        const auto label = (item.empty() ? "sin_tractor" : item) + (full ? "_bodega_llena" : "");
        const auto group = "salvamento-" + std::to_string(static_cast<int>(distance));
        metric(group, label, "traccion_si_o_no", firstPull);
        metric(group, label, "toneladas_recogidas", tug->Cargo().Get("Metal"));
        metric(group, label, "fotogramas_o_menos1", crate->Count() ? -1 : t);
        metric(group, label, "energia_gastada_en_traccion", spent);
        return std::pair(firstPull, tug->Cargo().Get("Metal"));
    };
    const auto control = trial("", 170., false);
    const auto nearRemos = trial(remos, 170., false);
    const auto nearVanilla = trial("Tractor Beam", 170., false);
    const auto farRemos = trial(remos, 280., false);
    const auto farVanilla = trial("Tractor Beam", 280., false);
    const auto full = trial(remos, 170., true);
    require(control == std::pair(false, 0), "Control drifted into the ship");
    require(nearRemos == std::pair(true, 4), "Remos did not recover the crate");
    require(nearVanilla == std::pair(true, 4), "Vanilla tractor comparison failed at 170");
    require(farRemos == std::pair(false, 0), "Remos exceeded its range");
    require(farVanilla == std::pair(true, 4), "Vanilla tractor comparison failed at 280");
    require(full == std::pair(false, 0), "Tractor pulled into a full hold");
}

void carrier()
{
    const auto strike = pulse("\tpiercing 1\n\t\"hull damage\" 100\n");
    const auto trial = [&](const string &model, const string &fighter, const string &stock,
        bool upgrade, bool ownDamage) {
        auto ship = factory(model);
        if(upgrade)
        {
            equip(*ship, stock, -1);
            equip(*ship, argos);
        }
        auto docked = factory(fighter);
        auto deployed = factory(fighter);
        hit(*docked, strike, .5);
        hit(*deployed, strike, .5);
        if(ownDamage)
            hit(*ship, strike, .35);
        require(ship->Carry(docked), "Fighter was not docked");
        const auto starting = docked->HullLevel();
        const auto missing = docked->MaxHull() - starting;
        require(missing > 0. && starting == deployed->HullLevel(), "Fighter damage fixture failed");
        int dockedFull = -1;
        int deployedFull = -1;
        double dockedAt30 = 0.;
        for(int t = 1; t <= 600; ++t)
        {
            step(*ship);
            step(*deployed);
            if(t == 30)
                dockedAt30 = docked->HullLevel() - starting;
            if(dockedFull < 0 && docked->HullLevel() >= docked->MaxHull() - .0001)
                dockedFull = t;
            if(deployedFull < 0 && deployed->HullLevel() >= deployed->MaxHull() - .0001)
                deployedFull = t;
        }
        const string group = "cubierta-" + model;
        const string label = string(upgrade ? "Argos" : "fabrica") + (ownDamage ? "_portanaves_danado" : "");
        metric(group, label, "casco_faltante_inicial", missing);
        metric(group, label, "casco_acoplado_delta_30f", dockedAt30);
        metric(group, label, "casco_acoplado_delta_600f", docked->HullLevel() - starting);
        metric(group, label, "casco_desplegado_delta_600f", deployed->HullLevel() - starting);
        metric(group, label, "acoplado_completo_fotogramas_o_menos1", dockedFull);
        metric(group, label, "desplegado_completo_fotogramas_o_menos1", deployedFull);
        require(dockedFull > 0 && (deployedFull < 0 || dockedFull < deployedFull),
            "No benefit was measured for a docked fighter");
        return dockedAt30;
    };
    const auto baseline = trial("Colonial Battlestar", "Viper Mk II", deck, false, false);
    const auto upgraded = trial("Colonial Battlestar", "Viper Mk II", deck, true, false);
    const auto damaged = trial("Colonial Battlestar", "Viper Mk II", deck, true, true);
    require(upgraded > baseline && damaged < upgraded, "Carrier repair priority or improvement failed");
    const string grav = "BSG Cylon Mantenimiento Grav";
    const auto cylon = trial("Cylon Basestar", "Cylon Raider (Hangar)", grav, false, false);
    const auto cylonArgos = trial("Cylon Basestar", "Cylon Raider (Hangar)", grav, true, false);
    require(cylonArgos > cylon, "Argos did not improve the Basestar's repair rate");
}

void heat()
{
    const auto heatPulse = pulse("\tpiercing 1\n\t\"heat damage\" 1200\n");
    for(const auto &item : {string(), string("BSG Industrial Acumulador termico de sales Caldera"),
        string("BSG Cylon Radiador hibrido Trama")})
    {
        auto ship = factory("Cylon Spectre");
        if(!item.empty())
            equip(*ship, item);
        const auto label = item.empty() ? "fabrica" : item;
        const auto starting = ship->HeatFraction();
        double peak = starting;
        double firstImpact = starting;
        for(int frame = 0; frame < 300; ++frame)
        {
            if(frame % 6 == 0)
                hit(*ship, heatPulse);
            if(!frame)
                firstImpact = ship->HeatFraction();
            step(*ship);
            peak = std::max(peak, ship->HeatFraction());
        }
        const auto after = ship->HeatFraction();
        for(int frame = 0; frame < 300; ++frame)
            step(*ship);
        require(peak > starting && ship->HeatFraction() < after, "Trial did not heat up and cool down");
        metric("termica-Spectre", label, "capacidad_termica", ship->MaxHeat());
        metric("termica-Spectre", label, "calor_inicial_pct", starting * 100.);
        metric("termica-Spectre", label, "calor_tras_primer_impacto_pct", firstImpact * 100.);
        metric("termica-Spectre", label, "pico_calor_pct", peak * 100.);
        metric("termica-Spectre", label, "calor_tras_5s_de_reposo_pct", ship->HeatFraction() * 100.);
    }
}

void campaign()
{
    // Actual hulls and weapons from production, with fixed cadence and no AI variance.
    // The injected impacts are a repeatable workload, not a replay of a mission.
    const auto sustained = [&](const string &hull, const string &item, const string &gun) {
        auto ship = factory(hull);
        if(!item.empty())
            equip(*ship, item);
        const auto *weapon = outfit(gun)->GetWeapon().get();
        require(weapon, "Missing weapon for campaign workload");
        const int reload = std::max(1, static_cast<int>(std::round(weapon->Reload())));
        int elapsed = 0;
        int shots = 0;
        for(; elapsed < 60000 && !ship->IsDisabled() && !ship->IsDestroyed(); ++elapsed)
        {
            if(elapsed % reload == 0)
            {
                hit(*ship, *weapon);
                ++shots;
            }
            step(*ship);
        }
        const auto group = "presion-" + hull;
        const auto label = item.empty() ? "fabrica" : item;
        metric(group, label, "fotogramas_hasta_incapacitacion", elapsed);
        metric(group, label, "impactos", shots);
        require(ship->IsDisabled() && !ship->IsDestroyed(), "Campaign combat did not reach the disable threshold");
        return elapsed;
    };
    const auto noArmor = sustained("Colonial Glaive", "", "Jugulator Heavy Cannon Battery");
    const auto armor = sustained("Colonial Glaive", cerbero, "Jugulator Heavy Cannon Battery");
    require(armor > noArmor, "Composite armor had no survival benefit");
    const auto noShieldRegulator = sustained("Cylon Hel", "", "Tempest Heavy Cannon Battery");
    const auto shieldRegulator = sustained("Cylon Hel", "BSG Cylon Modulador de fase Umbral", "Tempest Heavy Cannon Battery");
    metric("presion-Cylon Hel", "Umbral", "variacion_pct", (shieldRegulator * 100. / noShieldRegulator) - 100.);

    for(const auto &item : {string(), aux, ascua})
    {
        auto ship = factory("Colonial Rhino");
        if(!item.empty())
            equip(*ship, item);
        ship->SetCommands(Command::FORWARD);
        const auto startFuel = ship->FuelLevel();
        for(int n = 0; n < 1800; ++n)
            step(*ship);
        const auto label = item.empty() ? "fabrica" : item;
        metric("travesia-Rhino-30s", label, "combustible_inicial", startFuel);
        metric("travesia-Rhino-30s", label, "combustible_final", ship->FuelLevel());
        metric("travesia-Rhino-30s", label, "energia_final", ship->EnergyLevel());
        metric("travesia-Rhino-30s", label, "saltos_disponibles", ship->JumpsRemaining(false));
        metric("travesia-Rhino-30s", label, "calor_final_pct", 100. * ship->HeatLevel() / ship->MaxHeat());
        require(item != ascua || startFuel - ship->FuelLevel() > 200., "Expected tylium cost was not observed");
    }
}

void deckScale()
{
    const auto strike = pulse("\tpiercing 1\n\t\"hull damage\" 100\n");
    const std::vector<std::vector<string>> carriers = {
        {"Colonial Battlestar", "Viper Mk II", deck},
        {"Cylon Basestar", "Cylon Raider (Hangar)", "BSG Cylon Mantenimiento Grav"},
    };
    for(const auto &type : carriers)
    {
        const int bays = factory(type[0])->BaysTotal("Fighter");
        for(const int count : {0, 1, 2, bays / 2, bays})
            for(const string &fit : {string("fabrica"), string("sin_modulo"), string("Argos")})
            {
                auto ship = factory(type[0]);
                if(fit != "fabrica")
                    equip(*ship, type[2], -1);
                if(fit == "Argos")
                    equip(*ship, argos);
                std::vector<shared_ptr<Ship>> wing;
                std::vector<double> initial;
                std::vector<int> repaired;
                for(int i = 0; i < count; ++i)
                {
                    auto craft = factory(type[1]);
                    hit(*craft, strike, i % 2 ? .75 : .5);
                    require(ship->Carry(craft), "Native bay capacity rejected the fighter");
                    initial.push_back(craft->HullLevel());
                    repaired.push_back(-1);
                    wing.push_back(craft);
                }
                const string group = "AR-07-" + type[0] + "-" + std::to_string(count);
                for(int frame = 1; frame <= 600; ++frame)
                {
                    step(*ship);
                    double delta = 0.;
                    for(int i = 0; i < count; ++i)
                    {
                        delta += wing[i]->HullLevel() - initial[i];
                        if(repaired[i] == -1 && wing[i]->HullLevel() >= wing[i]->MaxHull() - 1e-6)
                            repaired[i] = frame;
                    }
                    if(frame == 1 || frame == 30 || frame == 60 || frame == 180 || frame == 600)
                    {
                        const auto suffix = std::to_string(frame);
                        metric(group, fit, "casco_total_recuperado_f" + suffix, delta);
                        metric(group, fit, "energia_portanaves_f" + suffix, ship->EnergyLevel());
                        metric(group, fit, "calor_portanaves_f" + suffix, ship->HeatLevel());
                        metric(group, fit, "combustible_portanaves_f" + suffix, ship->FuelLevel());
                    }
                }
                require(ship->BaysFree("Fighter") == bays - count, "Fighter count changed during repair");
                for(int i = 0; i < count; ++i)
                {
                    require(wing[i]->HullLevel() <= wing[i]->MaxHull() + 1e-6, "Fighter repairs exceeded capacity");
                    metric(group, fit, "caza_" + std::to_string(i + 1) + "_fotograma_completo", repaired[i]);
                }
            }
    }
}

void deckPressure()
{
    const auto strike = pulse("\tpiercing 1\n\t\"hull damage\" 100\n");
    const std::vector<std::vector<string>> ships = {
        {"Colonial Battlestar", "Viper Mk II", deck},
        {"Cylon Basestar", "Cylon Raider (Hangar)", "BSG Cylon Mantenimiento Grav"},
    };
    for(const auto &type : ships)
        for(const string &fit : {string("fabrica"), string("sin_modulo"), string("Argos")})
            for(const string &load : {string("continuo"), string("intermitente"), string("sin_reserva")})
            {
                auto ship = factory(type[0]);
                auto craft = factory(type[1]);
                auto deployed = factory(type[1]);
                if(fit != "fabrica")
                    equip(*ship, type[2], -1);
                if(fit == "Argos")
                    equip(*ship, argos);
                hit(*ship, strike, 3.5);
                hit(*craft, strike, .75);
                hit(*deployed, strike, .75);
                require(ship->Carry(craft), "Fighter needs a compatible bay");
                const string group = "AR-08-" + type[0] + "-" + load;
                for(int frame = 1; frame <= 900; ++frame)
                {
                    if(frame <= 360 && frame % (load == "continuo" ? 6 : 60) == 0)
                        hit(*ship, strike, .2);
                    if(frame <= 360 && load == "sin_reserva")
                        ship->TransferEnergy(ship->EnergyLevel(), nullptr);
                    step(*ship);
                    step(*deployed);
                    if(frame == 1 || frame == 120 || frame == 360 || frame == 600 || frame == 900)
                    {
                        const auto suffix = std::to_string(frame);
                        metric(group, fit, "dano_portanaves_f" + suffix, ship->MaxHull() - ship->HullLevel());
                        metric(group, fit, "dano_caza_acoplado_f" + suffix, craft->MaxHull() - craft->HullLevel());
                        metric(group, fit, "dano_caza_desplegado_f" + suffix, deployed->MaxHull() - deployed->HullLevel());
                        metric(group, fit, "energia_f" + suffix, ship->EnergyLevel());
                        metric(group, fit, "calor_f" + suffix, ship->HeatLevel());
                        metric(group, fit, "combustible_f" + suffix, ship->FuelLevel());
                    }
                }
                require(craft->HullLevel() <= craft->MaxHull() + 1e-6, "Deck damage exceeded the craft hull bounds");
            }
}

void energyDemand(bool historical)
{
    // El pulso eléctrico es una carga controlada, no una salva ni una misión.
    // Cuenta energía no servida antes de cada pulso para detectar el efecto
    // aunque las baterías converjan al mismo estado final.
    const auto demand = pulse("\tpiercing 1\n\t\"energy damage\" 20\n");
    for(const string &model : {string("Colonial Rhino"), string("Colonial Halberd")})
        for(const auto &item : {string(), aux, ascua})
        {
            if(historical && item == ascua)
                continue;
            auto ship = factory(model);
            if(!item.empty())
                equip(*ship, item);
            ship->SetCommands(Command::FORWARD | Command::LEFT);
            double unserved = 0.;
            double low = ship->EnergyLevel();
            const auto label = item.empty() ? "fabrica" : item;
            for(int frame = 1; frame <= 7200; ++frame)
            {
                if(frame % 2 == 0)
                {
                    unserved += std::max(0., 20. - ship->EnergyLevel());
                    hit(*ship, demand);
                }
                step(*ship);
                low = std::min(low, ship->EnergyLevel());
                if((frame <= 1800 && frame % 60 == 0) || frame % 600 == 0)
                {
                    const string group = "AS-03-" + model + "-" + std::to_string(frame);
                    metric(group, label, "energia", ship->EnergyLevel());
                    metric(group, label, "energia_minima", low);
                    metric(group, label, "energia_no_servida_acumulada", unserved);
                    metric(group, label, "combustible", ship->FuelLevel());
                    metric(group, label, "calor", ship->HeatLevel());
                }
            }
            require(ship->FuelLevel() >= 0., "Fuel became negative");
        }
}

void converterThreshold()
{
    const auto sample = [](double fuel, bool fitted) {
        auto ship = factory("Colonial Rhino");
        if(fitted)
            equip(*ship, ascua);
        ship->TransferEnergy(ship->EnergyLevel(), nullptr);
        ship->TransferFuel(ship->FuelLevel() - fuel, nullptr);
        const auto initial = ship->FuelLevel();
        step(*ship);
        const string group = "AS-02-" + std::to_string(fuel);
        const string label = fitted ? "Ascua" : "fabrica";
        metric(group, label, "combustible_inicial", initial);
        metric(group, label, "combustible_final", ship->FuelLevel());
        metric(group, label, "energia_final", ship->EnergyLevel());
        metric(group, label, "calor_final", ship->HeatLevel());
        require(ship->FuelLevel() >= 0., "Converter produced negative fuel");
        return std::pair(initial - ship->FuelLevel(), ship->EnergyLevel());
    };
    for(double fuel : {0., .115, .116, .119, .12, .121, 1.})
    {
        const auto base = sample(fuel, false);
        const auto converter = sample(fuel, true);
        const bool usedFuel = converter.first - base.first > .1;
        // El motor añade la captación del sistema antes de convertir. El
        // control de fábrica mide esa aportación con la misma carga inicial.
        const double fuelAfterGeneration = fuel - base.first;
        if(std::abs(fuelAfterGeneration - .12) > 1e-8)
            require(usedFuel == (fuelAfterGeneration > .12), "Converter spent fuel on the wrong side of its threshold");
        if(usedFuel)
            require(converter.second > base.second + 2.9, "Converter did not return energy");
        else
            require(converter.second <= base.second + 1e-6, "Converter generated energy without consuming fuel");
    }
}

void compatibility()
{
    const string grav = "BSG Cylon Mantenimiento Grav";
    const string fenix = "BSG Colonial Arranque de contingencia Fenix";
    const string nexo = "BSG Cylon Bus superconductor Nexo";
    const auto fit = [](const string &caseName, Ship &ship, const string &item) {
        const int quantity = ship.Attributes().CanAdd(*outfit(item), 1);
        metric(caseName, item, "unidad_admisible", quantity);
        return quantity;
    };
    const std::vector<std::pair<string, string>> carriers = {{"Colonial Battlestar", deck}, {"Cylon Basestar", grav}};
    for(const auto &[model, stock] : carriers)
    {
        auto ship = factory(model);
        const string group = "AR-10-" + model;
        require(!fit(group + "-fabrica", *ship, argos), "Stock repair should occupy the control channel");
        equip(*ship, stock, -1);
        require(fit(group + "-sin_reparador", *ship, argos), "Argos should fit a free service socket");
        equip(*ship, argos);
        for(const auto &item : {argos, deck, grav, fenix, nexo, ascua})
            fit(group + "-con_Argos", *ship, item);
    }
    auto rhino = factory("Colonial Rhino");
    equip(*rhino, aux);
    require(!fit("AS-06-Rhino-con_auxiliar", *rhino, ascua), "Two power modules used the same channel");
    equip(*rhino, aux, -1);
    equip(*rhino, ascua);
    const std::vector<string> alternatives = {aux, nexo, fenix, "BSG Colonial Banco de condensadores Atlas",
        "BSG Cylon Radiador hibrido Trama", "BSG Cylon Desviador de alimentacion Vesta",
        "BSG Cylon Membranas de estanqueidad Sutura", "BSG Industrial Deposito intermodal de tylium",
        "BSG Industrial Acumulador termico de sales Caldera", "BSG Industrial Panel de transito Heliostato"};
    for(const auto &item : alternatives)
        fit("AS-06-Rhino-con_Ascua", *rhino, item);
}
} // namespace

int main(int argc, char *argv[])
{
    try
    {
        const string mode = argc > 1 ? argv[argc - 1] : "";
        const bool historical = mode == "--historical";
        const bool fitting = mode == "--compatibilidad";
        if(historical || fitting)
            argv[argc - 1] = nullptr;
        Files::Init(argv);
        Preferences::Load();
        PluginManager::LoadSettings();
        Random::SetFixedSeed(42);
        PlayerInfo player;
        TaskQueue::SetWorkerThreadCount(4);
        TaskQueue queue;
        GameData::BeginLoad(queue, player, false, false, true).get();
        while(SpriteLoadManager::Progress() < 1.)
        {
            queue.ProcessSyncTasks();
            std::this_thread::yield();
        }
        GameData::FinishLoading();
        GameData::GetMaskManager().ScaleMasks();
        location = GameData::Systems().Find("Forgewater");
        require(location, "The Cyrannus campaign system is not loaded");
        std::cout << std::setprecision(9) << "ensayo,configuracion,metrica,valor\n";
        int failures = 0;
        const auto run = [&](const string &name, auto trial) {
            try
            {
                trial();
                std::cerr << "PASS " << name << '\n';
            }
            catch(const std::exception &issue)
            {
                std::cerr << "FAIL " << name << ": " << issue.what() << '\n';
                ++failures;
            }
        };
        if(historical)
        {
            run("demanda electrica AS-03 (preexpansion)", [] { energyDemand(true); });
            return failures ? 1 : 0;
        }
        if(fitting)
        {
            run("combinaciones AR-10 y AS-06", compatibility);
            return failures ? 1 : 0;
        }
        run("estados", states);
        run("abordaje", boarding);
        run("escaneo", [&] { scan(player); });
        run("salvamento", salvage);
        run("cubierta", carrier);
        run("termica", heat);
        run("perfiles de campana", campaign);
        run("escala de cubierta AR-07", deckScale);
        run("presion de cubierta AR-08 y AR-09", deckPressure);
        run("demanda electrica AS-03", [] { energyDemand(false); });
        run("umbral de combustible AS-02", converterThreshold);
        return failures ? 1 : 0;
    }
    catch(const std::exception &failure)
    {
        std::cerr << "FAIL: " << failure.what() << '\n';
        return 1;
    }
}
