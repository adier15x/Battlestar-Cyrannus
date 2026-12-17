#include "AI.h"
#include "CaptureOdds.h"
#include "CargoHold.h"
#include "CollisionSet.h"
#include "Command.h"
#include "ConditionsStore.h"
#include "DamageDealt.h"
#include "DamageProfile.h"
#include "DataFile.h"
#include "Files.h"
#include "Fleet.h"
#include "Flotsam.h"
#include "GameData.h"
#include "Government.h"
#include "Outfit.h"
#include "Mission.h"
#include "PilotProfile.h"
#include "Planet.h"
#include "PlayerInfo.h"
#include "PluginManager.h"
#include "Politics.h"
#include "Preferences.h"
#include "Projectile.h"
#include "Random.h"
#include "Set.h"
#include "Ship.h"
#include "ShipEvent.h"
#include "Shop.h"
#include "StartConditions.h"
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
#include <string_view>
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

void patrols(PlayerInfo &player)
{
    struct Patrol {
        string faction;
        string system;
        string hull;
        string boardingKit;
        string repair;
    };
    const std::vector<Patrol> patrols = {
        {"BSG Colonial", "Picon (BSG)", "Colonial Raptor", infanteria,
            "BSG Colonial Arranque de contingencia Fenix"},
        {"BSG Cylon", "Cylon Foundry", "Cylon Heavy Raider", brecha, "BSG Cylon Mantenimiento Grav"}
    };
    const auto strike = pulse("\tpiercing 1\n\t\"hull damage\" 450\n");
    for(const auto &[faction, system, hull, boardingKit, repair] : patrols)
    {
        location = GameData::Systems().Find(system);
        require(location, "Missing patrol system: " + system);
        player.SetSystem(*location);
        const auto *government = GameData::Governments().Find(faction);
        require(government && government->CanEnforce(location), "Missing patrol authority: " + faction);
        government->SetReputation(20.);
        const string inspection = hull + " (Puesto de inspeccion)";
        const string recovery = hull + " (Recuperacion veterana)";
        const auto *fleet = GameData::Fleets().Find("BC Guardia " + faction.substr(4));
        require(fleet, "Missing flight patrol: " + faction);

        // Use a production patrol at fixed positions to measure its two scan
        // channels independently of acceleration and pursuit.
        const auto inspect = [&](const string &label, const string &variant, bool unfit, int distance) {
            AI::List<Ship> ships;
            shared_ptr<Ship> scanner;
            for(int attempt = 0; attempt < 128 && !scanner; ++attempt)
            {
                ships.clear();
                fleet->Place(*location, ships, false, false);
                for(const auto &ship : ships)
                    if(ship->VariantName() == variant)
                        scanner = ship;
            }
            require(scanner && ships.size() == 2 && !scanner->GetParent(), "Scanner must lead its patrol: " + variant);
            const auto escort = std::ranges::find_if(ships, [&](const auto &ship) { return ship->GetParent() == scanner; });
            require(escort != ships.end(), "Scanner lost its patrol escort: " + variant);
            (*escort)->Place(Point(-200., 0.), Point(), Angle(), false);
            scanner->Place(Point(), Point(), Angle(), false);
            if(unfit)
                equip(*scanner, aduana, -1);
            auto target = factory("Star Barge", Point(distance, 0.));
            ships.push_back(target);
            AI::List<Minable> minables;
            AI::List<Flotsam> flotsam;
            AI ai(player, ships, minables, flotsam);
            Command keys;
            step(*scanner);
            step(*target);
            int cargo = -1;
            int outfits = -1;
            std::list<ShipEvent> events;
            for(int frame = 1; frame <= 600; ++frame)
            {
                ai.Step(keys);
                const int result = scanner->Scan(player);
                if((result & ShipEvent::SCAN_CARGO) && cargo < 0)
                    cargo = frame;
                if((result & ShipEvent::SCAN_OUTFITS) && outfits < 0)
                    outfits = frame;
                if(result)
                {
                    events.emplace_back(scanner, target, result);
                    ai.UpdateEvents(events);
                    events.clear();
                }
            }
            const auto group = "IA-escaneo-" + faction + "-" + std::to_string(distance);
            metric(group, label, "carga_fotogramas_o_menos1", cargo);
            metric(group, label, "equipos_fotogramas_o_menos1", outfits);
            return std::pair(cargo, outfits);
        };
        require(inspect("control", inspection, true, 150) == std::pair(-1, -1), "Scanner control failed");
        const auto [aduanaCargo, aduanaOutfits] = inspect("Aduana", inspection, false, 150);
        require(aduanaCargo > 0 && aduanaOutfits < 0, "Aduana did not complete its cargo scan: " + faction);
        require(inspect("Aduana", inspection, false, 280) == std::pair(-1, -1), "Aduana exceeded its scan range");
        const auto [dradisCargo, dradisOutfits] = inspect("DRADIS", hull + " (Enlace de patrulla)", false, 280);
        require(dradisOutfits > 0, "DRADIS did not scan outfits: " + faction);
        require(faction == "BSG Cylon" ? dradisCargo > 0 : dradisCargo < 0,
            "DRADIS cargo scan did not match the faction's capability: " + faction);

        // Measure capturing an NPC of the actual patrol at equal crew.
        // The opposing boarding party carries its faction's standard kit.
        auto attacker = factory("Star Barge");
        attacker->AddCrew(2 - attacker->Crew());
        equip(*attacker, faction == "BSG Colonial" ? brecha : infanteria, 2);
        auto defender = factory(inspection);
        defender->SetGovernment(government);
        defender->AddCrew(2 - defender->Crew());
        require(attacker->Crew() == 2 && defender->Crew() == 2, "Invalid boarding crew");
        const auto capture = [&](const string &label) {
            CaptureOdds odds(*attacker, *defender);
            odds.Calculate();
            const auto chance = odds.Odds(2, 2);
            metric("abordaje-NPC-" + faction, label, "probabilidad_captura_pct", chance * 100.);
            metric("abordaje-NPC-" + faction, label, "potencia_defensa", odds.DefenderPower(2));
            return chance;
        };
        const auto equipped = capture("dos equipos en el defensor");
        equip(*defender, boardingKit, -2);
        require(capture("control sin equipo del defensor") > equipped, "No boarding protection: " + faction);

        // Match both control and refit on the same hull. The incoming damage
        // represents a break in combat followed by four seconds of disengagement.
        const auto recover = [&](const string &label, bool unfit) {
            auto ship = factory(recovery);
            ship->SetGovernment(government);
            if(unfit)
                equip(*ship, repair, -1);
            hit(*ship, strike);
            const auto damaged = ship->HullLevel();
            const auto fuel = ship->FuelLevel();
            for(int frame = 0; frame < 240; ++frame)
                step(*ship);
            const auto recovered = ship->HullLevel() - damaged;
            metric("recuperacion-NPC-" + faction, label, "casco_recuperado_4s", recovered);
            metric("recuperacion-NPC-" + faction, label, "combustible_consumido_4s", fuel - ship->FuelLevel());
            return recovered;
        };
        const auto baseline = recover("control", true);
        require(recover("veterano", false) > baseline, "No veteran repair benefit: " + faction);
    }
}

void patrol_certification(PlayerInfo &player)
{
    struct Campaign {
        string faction;
        string start;
        string port;
        string hull;
        string installedScanner;
    };
    const std::vector<Campaign> campaigns = {
        {"Colonial", "bsg_colonial_pilot", "Forgewater Anchorage", "Colonial Raptor (Artillery)",
            "BSG Colonial DRADIS Pasivo"},
        {"Cylon", "bsg_cylon_pilot", "Vector Quarry Anchorage", "Cylon Heavy Raider (Artillery)",
            "BSG Cylon DRADIS Integrado"}
    };
    for(const auto &[faction, startId, port, hull, installedScanner] : campaigns)
    {
        const auto &starts = GameData::StartOptions();
        const auto start = std::ranges::find(starts, startId, &StartConditions::Identifier);
        require(start != starts.end(), "Missing campaign: " + startId);
        player.New(*start, std::make_shared<PilotProfile>());
        const auto *planet = GameData::Planets().Find(port);
        require(planet && planet->GetSystem(), "Missing campaign port: " + port);
        location = planet->GetSystem();
        player.SetSystem(*location);
        player.SetPlanet(planet);
        auto ship = factory(hull);
        ship->SetPlanet(planet);
        player.CaptureShip(ship);
        player.UpdateCargoCapacities();
        require(player.Flagship() == ship.get(), "Missing campaign flagship: " + hull);
        equip(*ship, installedScanner, -1);
        const string missionPrefix = "BSG16 " + faction + " Escort ";
        player.Conditions().Set(missionPrefix + "1: done", 1);
        const auto *mission = GameData::Missions().Find(missionPrefix + "2");
        require(mission, "Missing certification mission: " + faction);
        for(const auto &item : {string("Cargo Scanner"), aduana, string("BSG Cylon DRADIS Integrado"),
            string("BSG Colonial DRADIS Pasivo")})
        {
            equip(*ship, item);
            const bool cargo = item != "BSG Colonial DRADIS Pasivo";
            require(mission->CanOffer(player) == cargo && mission->CanAccept(player) == cargo,
                "Certification rejected scanner interoperability: " + faction + " / " + item);
            equip(*ship, item, -1);
        }
        const auto *generic = outfit("Cargo Scanner");
        require(player.Cargo().Add(generic, 1) == 1, "Cannot stage a scanner in cargo");
        require(!mission->CanOffer(player) && !mission->CanAccept(player), "Uninstalled scanner opened certification");

        const string permit = "BSG " + faction + " Certificacion de escolta especial";
        for(const bool certified : {false, true})
        {
            if(certified)
                player.AddLicense(permit);
            int systems = 0;
            for(const auto &[name, system] : GameData::Systems())
                for(const auto &side : {"BC Guardia Colonial", "BC Guardia Cylon"})
                {
                    const auto *regular = GameData::Fleets().Find(side);
                    const auto *veterans = GameData::Fleets().Find(string(side) + " Reforzada");
                    require(regular && veterans, "Missing orbital guard profile");
                    const auto &fleets = system.Fleets();
                    const auto uses = std::ranges::find(fleets, regular, &RandomEvent<Fleet>::Get);
                    if(uses == fleets.end())
                        continue;
                    const auto reinforced = std::ranges::find(fleets, veterans, &RandomEvent<Fleet>::Get);
                    require(reinforced != fleets.end() && uses->Period() == reinforced->Period(),
                        "Guard cadence mismatch: " + name);
                    require(uses->CanTrigger() == !certified && reinforced->CanTrigger() == certified,
                        "Veteran guard trigger ignored certification: " + faction + " / " + name);
                    ++systems;
                }
            require(systems == 10, "Unexpected orbital guard coverage");
        }
        const auto *sagittaron = GameData::Systems().Find("Sagittaron (BSG)");
        const auto *regular = GameData::Fleets().Find("BC Guardia Colonial");
        const auto *reinforced = GameData::Fleets().Find("BC Guardia Colonial Reforzada");
        require(sagittaron && regular && reinforced, "Missing Sagittaron patrol profiles");
        player.Conditions().Set("bsg jano colonial outcome relief", 1);
        require(std::ranges::none_of(sagittaron->Fleets(), [&](const auto &entry) {
            return entry.Get() == reinforced && entry.CanTrigger();
        }), "Reinforced guard returned after Jano relief");
        player.RemoveLicense(permit);
        require(std::ranges::none_of(sagittaron->Fleets(), [&](const auto &entry) {
            return entry.Get() == regular && entry.CanTrigger();
        }), "Regular guard returned after Jano relief");
        std::cerr << "PASS certificacion " << faction << '\n';
    }
}

void patrol_market(PlayerInfo &player)
{
    struct Market {
        string port;
        string shop;
    };
    struct Route {
        string faction;
        string academy;
        string starter;
        string alternate;
        std::vector<Market> stops;
    };
    const std::vector<Route> routes = {
        {"Colonial", "BSG Colonial Flight Academy", "Colonial Raptor (Artillery)", "Colonial Viper", {
            {"Caprica Highport", "BSG Inspeccion de Caprica"},
            {"BC Forgewater Repair Dock", "BSG Carena de Forgewater"},
            {"Picon (BSG)", "BSG Equipamiento militar de Picon"},
        }},
        {"Cylon", "BSG Cylon Flight Academy", "Cylon Heavy Raider (Artillery)", "Cylon Raider", {
            {"Vector Quarry Anchorage", "BSG Inspeccion de Vector Quarry"},
            {"Ash Refinery Anchorage", "BSG Mantenimiento de Ash Refinery"},
            {"Cylon Foundry", "BSG Equipamiento militar de Cylon Foundry"},
        }},
    };
    for(const auto &[faction, academy, starter, alternate, stops] : routes)
    {
        const auto *school = GameData::Planets().Find(academy);
        require(school && !school->HasOutfitter(), "Unexpected academy outfitter: " + academy);
        // Use the allocation and the native day-one ship prices; this is a
        // controlled budget, even in the two later progression checkpoints.
        constexpr int64_t allocation = 3100000;
        const string license = "BSG " + faction + " Certificacion de escolta especial";
        for(const auto &model : {starter, alternate})
        {
            const auto *ship = GameData::Ships().Find(model);
            require(ship && school->ShipyardStock().Has(ship), "Ship unavailable in academy: " + model);
            const auto budget = allocation - ship->Cost();
            require(budget >= 0, "Academy ship exceeds allocation: " + model);
            metric("academia-" + faction, model, "remanente_por_precio_de_fabrica", budget);
            for(const auto &[port, shopName] : stops)
            {
                const auto *planet = GameData::Planets().Find(port);
                const auto *shop = GameData::Outfitters().Find(shopName);
                require(planet && shop && planet->HasOutfitter(), "Missing Phase 1 shop: " + port);
                const bool military = port == stops.back().port;
                std::vector<const Outfit *> offers(shop->Stock().begin(), shop->Stock().end());
                std::ranges::sort(offers, {}, &Outfit::TrueName);
                for(const bool certified : {false, true})
                {
                    if(certified && !military)
                        continue;
                    if(certified)
                        player.AddLicense(license);
                    const auto group = "mercado-" + faction + "-" + port + "-" + model
                        + (certified ? "-certificado" : "-sin-certificar");
                    int buyable = 0;
                    int installable = 0;
                    const auto &localStock = planet->OutfitterStock();
                    for(const auto *item : offers)
                    {
                        require(localStock.Has(item), "Shop is not attached to port: " + port);
                        bool licensed = true;
                        for(const auto &permit : item->Licenses())
                        {
                            require(!localStock.Has(GameData::Outfits().Find(permit + " License")),
                                "Certification can unexpectedly be bought at " + port);
                            licensed &= player.HasLicense(permit);
                        }
                        const bool buy = licensed && item->Cost() <= budget;
                        const bool install = buy && ship->Attributes().CanAdd(*item, 1) == 1;
                        buyable += buy;
                        installable += install;
                        metric(group, item->TrueName(), "precio", item->Cost());
                        metric(group, item->TrueName(), "comprable", buy);
                        metric(group, item->TrueName(), "instalable_sin_sustitucion", install);
                    }
                    require(buyable == (military && !certified ? 0 : static_cast<int>(offers.size())),
                        "Unexpected offer eligibility: " + group);
                    metric(group, "total", "comprables", buyable);
                    metric(group, "total", "instalables_sin_sustitucion", installable);
                    player.RemoveLicense(license);
                }
            }
        }
    }
}
} // namespace

int main(int, char *argv[])
{
    try
    {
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
        const std::string_view mode = argv[1] ? argv[1] : "";
        if(mode == "--patrullas")
            run("patrullas", [&] { patrols(player); });
        else if(mode == "--certificaciones")
            run("certificaciones", [&] { patrol_certification(player); });
        else if(mode == "--mercado-patrullas")
            run("mercados de patrulla", [&] { patrol_market(player); });
        else
        {
            run("estados", states);
            run("abordaje", boarding);
            run("escaneo", [&] { scan(player); });
            run("salvamento", salvage);
            run("cubierta", carrier);
            run("termica", heat);
            run("perfiles de campana", campaign);
        }
        return failures ? 1 : 0;
    }
    catch(const std::exception &failure)
    {
        std::cerr << "FAIL: " << failure.what() << '\n';
        return 1;
    }
}
