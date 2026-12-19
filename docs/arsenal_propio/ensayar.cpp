// Ensayos con las clases de simulación de Endless Sky 0.11.4.
#include "Files.h"
#include "Flotsam.h"
#include "GameData.h"
#include "Outfit.h"
#include "PlayerInfo.h"
#include "PluginManager.h"
#include "Preferences.h"
#include "Projectile.h"
#include "Random.h"
#include "Set.h"
#include "Ship.h"
#include "TaskQueue.h"
#include "Visual.h"
#include "Weapon.h"
#include <algorithm>
#include "image/Sprite.h"
#include "image/SpriteLoadManager.h"

#include <array>
#include <iostream>
#include <stdexcept>
#include <thread>

namespace {
void Check(bool good, const std::string &message)
{
    if (!good)
        throw std::runtime_error(message);
}

using Case = std::pair<const char *, const char *>;
const std::array<Case, 22> cases{{
    {"Colonial Maul", "Saber Medium Cannon Battery"},
    {"Colonial Jotunn", "Talon Heavy Cannon Battery"},
    {"Cylon Wraith", "Mauler Medium Cannon Battery"},
    {"Cylon Jormung", "Eradicator Heavy Cannon Battery"},
    {"Colonial Miner", "Mole Industrial Medium Cannon Battery"},
    {"Colonial Jotunn", "Colonial HD-M50 Thunderbolt Battery (Shield)"},
    {"Colonial Jotunn", "Colonial HD-M50 Thunderbolt Battery (Hull)"},
    {"Cylon Jormung", "Cylon Punisher Battery (Shield)"},
    {"Cylon Jormung", "Cylon Punisher Battery (Hull)"},
    {"Colonial Jotunn", "Colonial HD-X40(M) Deluge Battery (Shield)"},
    {"Colonial Jotunn", "Colonial HD-X40(M) Deluge Battery (Hull)"},
    {"Cylon Jormung", "Cylon Saturation XL Battery (Shield)"},
    {"Cylon Jormung", "Cylon Saturation XL Battery (Hull)"},
    {"Cylon Freighter", "BC Cylon Dual Laser Turret"},
    {"Colonial Freighter", "G2Dual Laser Turret"},
    {"Colonial Freighter", "R2 Laser Turret"},
    {"Colonial Freighter", "R2Dual Laser Turret"},
    {"Colonial Freighter", "R2Heavy Laser Turret"},
    {"Colonial Jotunn", "R4Dual Turbolaser Turret"},
    {"BSG Colonial Ore Miner", "BC col Mining Laser Turret"},
    {"BSG Colonial Ore Miner", "BSG Industrial Torreta tractora de estiba Remos"},
    {"BSG Prospecting Skiff", "BC cyl Mining Laser Turret"},
}};

void TestMount(const Case &test)
{
    const auto &[shipName, outfitName] = test;
    const Ship *model = GameData::Ships().Find(shipName);
    const Outfit *outfit = GameData::Outfits().Find(outfitName);
    Check(model && outfit && outfit->GetWeapon(), outfitName);
    const Weapon &weapon = *outfit->GetWeapon();
    const Sprite *hardpoint = weapon.HardpointSprite().GetSprite();
    Check(hardpoint && hardpoint->Frames(), std::string("Montaje ausente: ") + outfitName);

    std::cout << "ARMA " << outfitName << " / " << shipName << " / "
              << hardpoint->Name() << " / " << hardpoint->Width() << 'x' << hardpoint->Height() << '\n';
    const Outfit *ammo = weapon.Ammo();
    const auto firstMount = std::find_if(model->Weapons().begin(), model->Weapons().end(),
        [outfit](const Hardpoint &entry) { return entry.IsTurret() && entry.GetOutfit() == outfit; });
    const auto firstTurret = std::find_if(model->Weapons().begin(), model->Weapons().end(),
        [](const Hardpoint &entry) { return entry.IsTurret(); });
    Check(firstTurret != model->Weapons().end(), std::string("Nave sin puerto compatible: ") + shipName);
    const Hardpoint &physical = firstMount == model->Weapons().end() ? *firstTurret : *firstMount;

    for (int facing : {0, 75, 210}) {
        auto ship = std::make_shared<Ship>(*model);
        ship->SetGovernment(GameData::PlayerGovernment());
        ship->Place(Point(45., -20.), Point(1.5, -.55), Angle(static_cast<double>(facing)), false);
        ship->Recharge();
        auto attributes = physical.GetBaseAttributes();
        if (firstMount == model->Weapons().end())
            attributes.isOmnidirectional = true;
        Hardpoint mount(physical.GetPoint()*2., attributes, true, outfit);
        const double before = mount.GetAngle().Degrees();
        for (int i = 0; i < 22; ++i)
            mount.Aim(*ship, 1.);
        const Angle angle = ship->Facing() + mount.GetAngle();
        const Point start = ship->Position() + ship->Facing().Rotate(mount.GetPoint())
                          + angle.Rotate(weapon.HardpointOffset());
        if (weapon.TurretTurn())
            Check(mount.GetAngle().Degrees() != before, std::string("No giró: ") + outfitName);

        std::vector<Visual> visuals;
        if (weapon.TractorBeam()) {
            auto target = std::make_shared<Ship>(*model);
            const Angle tugAim = ship->Facing() + Angle(35.);
            const Point tugMount = ship->Position() + ship->Facing().Rotate(mount.GetPoint());
            target->Place(tugMount + tugAim.Unit()*70., {}, tugAim, false);
            Flotsam debris("Food", 1);
            debris.Place(*target, Point());
            mount.Reload();
            Check(mount.FireTractorBeam(*ship, debris, visuals) && !visuals.empty(), "Remos sin enganche");
            Check((mount.GetAngle() - Angle(35.)).Unit().Y() < -.9999, "Remos no sigue el objeto");
            std::cout << "  tractor " << facing << " grados / " << visuals.size() << " efecto(s)\n";
            continue;
        }
        if (ammo)
            ship->AddOutfit(ammo, 12);
        const int count = ammo ? ship->OutfitCount(ammo) : 0;
        std::vector<Projectile> fired;
        mount.Reload();
        const int shots = std::max(1, weapon.BurstCount());
        Check(mount.IsReady(), std::string("No listo: ") + outfitName);
        for (int i = 0; i < shots; ++i) {
            if (i) {
                for (int wait = 0; !mount.IsReady() && wait < 180; ++wait)
                    mount.Step();
                Check(mount.IsReady(), "La ráfaga no termina su intervalo de recarga");
            }
            const Point expected = start - ship->Velocity()*.5;
            mount.Fire(*ship, fired, visuals);
            Check((fired.back().Position()-expected).Length() < 1.e-7, "Origen físico del disparo");
            const auto *sprite = fired.back().GetWeapon().ProjectileSprite().GetSprite();
            Check(sprite && sprite->Frames(), "Proyectil sin fotogramas");
        }
        Check(fired.size() == static_cast<unsigned>(shots), "Número de disparos");
        if (ammo)
            Check(count-ship->OutfitCount(ammo) == shots*weapon.AmmoUsage(), "Consumo por ráfaga");
        if (std::string(outfitName).find("Mining") != std::string::npos)
            Check(weapon.CanCollideMinables() && weapon.MinableDamage() > 0., "Daño de excavación");
        std::cout << "  " << facing << " grados / " << shots << " disparos / "
                  << (ammo ? count-ship->OutfitCount(ammo) : 0) << " consumidos / "
                  << weapon.ShieldDamage() << " escudo / " << weapon.HullDamage()
                  << " casco / " << weapon.MinableDamage() << " mineral\n";
    }
}
}

int main(int, char *argv[])
{
    Files::Init(argv);
    Preferences::Load();
    PluginManager::LoadSettings();
    PlayerInfo player;
    TaskQueue::SetWorkerThreadCount(2);
    TaskQueue queue;
    GameData::BeginLoad(queue, player, false, false, true).get();
    while (SpriteLoadManager::Progress() < 1.) {
        queue.ProcessSyncTasks();
        std::this_thread::yield();
    }
    GameData::FinishLoading();
    Random::Seed(42);
    try {
        for (const auto &test: cases)
            TestMount(test);
    } catch (const std::exception &failure) {
        std::cerr << failure.what() << '\n';
        return 1;
    }
    std::cout << "ENSAYOS_OK\n";
}
