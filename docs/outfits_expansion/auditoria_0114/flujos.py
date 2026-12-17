"""Escenarios integrados de persistencia y autonomía usados por ejecutar.py."""
from types import SimpleNamespace

from ejecutar import (ARGOS, ASCUA, CONTROL, GRAV, HARNESS, SYSTEM, amount, assign, attribute,
                     condition, key, launch, native, pilot, purchase_fixture, scenario, select_item, step)

CARRIERS = {
    "colonial": ("Colonial Battlestar", CONTROL, "Viper Mk II", 16),
    "cylon": ("Cylon Basestar", GRAV, "Cylon Raider (Hangar)", 24),
}
AUX = "BSG Colonial Auxiliary Power Module"
ARRIVAL = "Balance Arrival System"
LINK = f'''
system "{SYSTEM}"
	link "{ARRIVAL}"

system "{ARRIVAL}"
	pos 53025 53700
	habitable 1000
	government Republic
	link "{SYSTEM}"
	object
		sprite "star/g0"
'''


def report(args, case, outfit, model, status, log):
    print(f"{status} {case}", flush=True)
    return case, outfit, model, status, str(log.relative_to(args.out))


def argos(args, side, record, build):
    model, replaced, fighter, bays = CARRIERS[side]
    name = f"argos-{side}"
    config = args.out / name
    fit = attribute("bsg hangar service capacity")
    pulse = attribute("hull repair rate")
    shop = key("o") + select_item(ARGOS, record["nombre"])
    licenses = f'has "license: {record["licencia"]}"'
    equipped = (amount(ARGOS, 1), amount(replaced, 0), f"{fit} == 0",
                f'{pulse} == "balance tasa equipada"', f'"flagship bays: Fighter" == {bays}',
                f'"ship model (all): {fighter}" == 2', licenses)
    removed = (amount(ARGOS, 0), amount(replaced, 0), f"{fit} == 1000",
               f'{pulse} == "balance tasa equipada" - 420', licenses)
    first = f"{name}-compra"
    setup = (assign("balance tasa equipada", pulse)
             + condition(*equipped, 'credits == "balance saldo compra"')
             + key("b") + condition(amount(ARGOS, 1), 'credits == "balance saldo compra"')
             + key("Return") + key("Escape") + launch() + condition(*equipped))
    fixture = purchase_fixture(args.repo, first, record, build, model=model, removed=replaced,
                               escorts=(fighter, fighter), extra=setup)
    outcomes = [native(args, first, fixture, config=config)]
    results = [report(args, first, ARGOS, model, *outcomes[-1])]
    load = key("l") * 2 + condition(f'has "flagship model: {model}"', 'has "flagship landed"')
    stages = (
        ("reinicio-1", condition(*equipped, 'credits == "balance saldo compra"') + launch()),
        ("reinicio-2-venta", condition(*equipped) + shop + key("s")
         + condition(*removed, 'credits > "balance saldo compra"')
         + assign("balance saldo venta", "credits") + key("Escape") + launch()),
        ("reinicio-3-recompra", condition(*removed, 'credits == "balance saldo venta"')
         + shop + key("b") + condition(*equipped)
         + assign("balance saldo recompra", "credits") + key("Escape") + launch()),
        ("reinicio-4", condition(*equipped, 'credits == "balance saldo recompra"')),
    )
    for suffix, body in stages:
        if outcomes[-1][0] != "PASS":
            break
        case = f"{name}-{suffix}"
        # Los nombres de caso son únicos y la partida se recarga en un proceso nuevo.
        outcomes.append(native(args, case, scenario(case, load + body), config=config))
        results.append(report(args, case, ARGOS, model, *outcomes[-1]))
    return results


def incompatible(args, model, side, record):
    case = f"argos-sin-toma-{side}"
    fixture, load = pilot(case, model)
    license_name = record["licencia"]
    checks = condition(f'{attribute("bsg hangar service capacity")} == 0', amount(ARGOS, 0))
    seq = (load + step("apply", f'set "license: {license_name}"') + checks
           + assign("balance saldo inicial", "credits") + key("o") + select_item(ARGOS, record["nombre"]) + key("b")
           + checks + condition('credits == "balance saldo inicial"'))
    status, log = native(args, case, HARNESS.format(outfit=ARGOS) + fixture + scenario(case, seq))
    return [report(args, case, ARGOS, model, status, log)]


def legacy_carrier(args, side, record):
    """Genera el guardado en la base histórica y lo carga en la revisión de prueba."""
    model, _, fighter, bays = CARRIERS[side]
    case = f"argos-antiguo-{side}"
    config = args.out / case
    old_case = case + "-crear"
    fixture, load = pilot(old_case, model, escorts=(fighter, fighter))
    field = attribute("bsg hangar service capacity")
    dock = condition(f'{field} == 0', f'"flagship bays: Fighter" == {bays}')
    old_args = SimpleNamespace(**{**vars(args), "repo": args.historical})
    status, log = native(old_args, old_case,
                         HARNESS.format(outfit=ARGOS) + fixture + scenario(old_case, load + dock + launch()),
                         config=config)
    results = [report(args, old_case, ARGOS, model, status, log)]
    if status != "PASS":
        return results
    link = config / "plugins/Battlestar-Cyrannus"
    link.unlink()
    link.symlink_to(args.repo, target_is_directory=True)
    # El puerto y stock de ensayo se conservan. El catálogo vuelve a definir
    # Argos, pero el guardado conserva los atributos de base serializados.
    after = (key("l") * 2 + condition(f'has "flagship model: {model}"', 'has "flagship landed"')
             + dock + step("apply", f'set "license: {record["licencia"]}"')
             + key("o") + select_item(ARGOS, record["nombre"]) + key("b") + condition(amount(ARGOS, 0), f"{field} == 0"))
    status, log = native(args, case, scenario(case, after), config=config)
    results.append(report(args, case, ARGOS, model, status, log))
    return results


def ftl(args, config, record, build):
    case = f"ftl-{config}"
    model = "Colonial Rhino"
    profile = args.out / case
    results = []
    if config == "fabrica":
        fixture, load = pilot(case, model, fuel=115)
        prefix = HARNESS.format(outfit=ASCUA).replace("recharges all", "recharges shields hull energy") + LINK + fixture
        seq = load + launch()
    else:
        item = record if config == "ascua" else {
            "id": AUX, "nombre": AUX, "licencia": "", "precio": "84000", "atributos": "energy generation 0.95",
        }
        if config == "auxiliar":
            # El precio de la fuente se fija a partir de la definición de producción.
            from ejecutar import price
            item["precio"] = str(price(args.repo, AUX))
        purchase = f"{case}-instalacion"
        fixture = purchase_fixture(args.repo, purchase, item, build, model=model, removed="",
                                   extra=key("Escape") + launch(), fuel=115)
        fixture = fixture.replace("recharges all", "recharges shields hull energy")
        status, log = native(args, purchase, fixture + LINK, config=profile)
        results.append(report(args, purchase, item["id"], model, status, log))
        if status != "PASS":
            return results
        prefix = ""
        seq = key("l") * 2 + condition(amount(item["id"], 1)) + launch()
    seq += assign("balance combustible salida", '"flagship fuel"')
    seq += step("label consumo") + step("apply", '"balance espera FTL" += 1')
    seq += step("branch consumo", '"balance espera FTL" < 360')
    seq += assign("balance combustible orden", '"flagship fuel"')
    seq += condition('"flagship fuel" < 100' if config == "ascua" else '"flagship fuel" == 115')
    seq += step("navigate", f'travel "{ARRIVAL}"') + step("input", "command jump")
    seq += step("label llegada") + step("apply", '"balance reloj salto" += 1')
    seq += step("branch llegada", '"balance reloj salto" < 720', f'not "flagship system: {ARRIVAL}"')
    target = SYSTEM if config == "ascua" else ARRIVAL
    seq += condition(f'has "flagship system: {target}"')
    seq += condition('"flagship fuel" >= 0' if config == "ascua" else
                     '"flagship fuel" == "balance combustible orden" - 100')
    status, log = native(args, case, prefix + scenario(case, seq), config=profile, timeout=150)
    return results + [report(args, case, ASCUA if config == "ascua" else AUX if config == "auxiliar" else "",
                             model, status, log)]
