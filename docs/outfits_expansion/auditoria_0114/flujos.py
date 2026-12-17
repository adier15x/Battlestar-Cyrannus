"""Escenarios integrados de persistencia y autonomía usados por ejecutar.py."""
from types import SimpleNamespace

from ejecutar import (ARGOS, ASCUA, CONTROL, GRAV, HARNESS, PORT, SYSTEM, amount, assign, attribute,
                     condition, key, launch, native, pilot, purchase_fixture, refit_outfits, scenario, select_item, step)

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


def ftl(args, config, record=None, build=None):
    case = f"ftl-{config}"
    model = "Colonial Rhino"
    profile = args.out / case
    item = {"fabrica": "", "auxiliar": AUX, "ascua": ASCUA, "ascua-comprado": ASCUA}[config]
    results = []
    if record:
        purchase = f"{case}-instalacion"
        fixture = purchase_fixture(args.repo, purchase, record, build, model=model, removed="",
                                   extra=key("Escape") + launch())
        status, log = native(args, purchase, fixture + LINK, config=profile)
        results.append(report(args, purchase, item, model, status, log))
        if status != "PASS":
            return results
        prefix = ""
        seq = key("l") * 2 + condition(amount(item, 1), '"flagship fuel" == 580')
    else:
        # El outfitter recarga recursos al instalar. Preparar la configuración
        # inicial permite comparar las tres rutas con la misma reserva exacta.
        outfits = refit_outfits(args.repo, model, "") + f'\t\t"{item}"\n' if item else ""
        fixture, load = pilot(case, model, outfits, fuel=115)
        prefix = HARNESS.format(outfit=ASCUA).replace("recharges all", "recharges shields hull energy") + LINK + fixture
        seq = load + condition('"flagship fuel" == 115')
    seq += step('debug "Perfil FTL cargado"')
    seq += launch() + step('debug "Perfil FTL en vuelo"')
    if item:
        seq += condition(amount(item, 1), f'{attribute("bsg ew power channel")} >= 0')
    seq += assign("balance combustible salida", '"flagship fuel"')
    seq += step("label consumo") + step("apply", '"balance espera FTL" += 1')
    limit = 4200 if record else 360
    seq += step("branch consumo", f'"balance espera FTL" < {limit}')
    seq += assign("balance combustible orden", '"flagship fuel"')
    seq += condition('"flagship fuel" < 100' if item == ASCUA else '"flagship fuel" == 115')
    seq += step('debug "Reserva verificada antes de ordenar el salto"')
    seq += step("navigate", f'travel "{ARRIVAL}"') + step("input", "command jump")
    seq += step("label llegada") + step("apply", '"balance reloj salto" += 1')
    seq += step("branch llegada", '"balance reloj salto" < 720', f'not "flagship system: {ARRIVAL}"')
    target = SYSTEM if item == ASCUA else ARRIVAL
    seq += condition(f'has "flagship system: {target}"')
    seq += condition('"flagship fuel" >= 0' if item == ASCUA else
                     '"flagship fuel" == "balance combustible orden" - 100')
    status, log = native(args, case, prefix + scenario(case, seq), config=profile, timeout=150)
    return results + [report(args, case, item, model, status, log)]


def capture(args):
    """Aborda, se retira y captura un casco legal en la interfaz nativa."""
    case = "argos-captura"
    prize = "Cylon Basestar"
    player = "Colonial Battlestar"
    assault = "BSG Cylon Equipo de brecha Centurion"
    port = PORT
    setup = f'''
government "Balance Prize Government"
	"player reputation" -100

ship "{player}" "zz Balance Boarding Capital"
	crew 180
{refit_outfits(args.repo, player, "")}		"{assault}" 6

ship "{prize}" "zz Balance Argos Prize"
{refit_outfits(args.repo, prize, GRAV)}		"{ARGOS}"

start "balance_capture"
	name "Balance Capture"
	description "Isolated native boarding trial."
	thumbnail "land/desert0"
	date 16 11 3013
	system "Balance Test System"
	planet "{port}"
	account
		credits 10000000
	set "balance capture pilot"
	set "bsg start test"
	conversation
		"Boarding trial."
		name
		"Ready."
			accept
	ship "zz Balance Boarding Capital"

mission "Balance Prize Capture Job"
	name "Balance Prize Capture"
	landing
	source "{port}"
	destination "{port}"
	to complete
		never
	on offer
		conversation
			"Board the prize."
				accept
	npc
		government "Balance Prize Government"
		personality derelict marked staying
		ship "zz Balance Argos Prize" "Argos Prize"
		on board
			set "balance boarded prize"
		on capture
			set "balance captured prize"
'''
    def wait(flag, name, frames):
        return step(f'label {name}') + step('apply', f'"balance {name}" += 1') + step(f'branch {name}', f'not "{flag}"', f'"balance {name}" < {frames}') + condition(f'has "{flag}"')
    data = ''.join(map(key,('n','Up','s','a','Tab','b','Return','Return','Return')))
    data += condition('has "Balance Prize Capture Job: active"', f'"outfit (flagship installed): {assault}" == 6',
                      '"flagship crew" >= 100', f'not "license: BSG Colonial Certificacion de escolta especial"')
    data += launch() + step('input','command board')
    data += wait('balance boarded prize','abordaje', 4800)
    data += key('c') + key('d') + condition('not "balance captured prize"')
    data += key('c') + key('a') * 15 + condition('has "balance captured prize"', f'"ship model (all): {prize}" == 1',
                                              f'"outfit (all installed): {ARGOS}" == 1')
    data += key('d') + step('navigate', f'"travel destination" "{port}"') + step('input','command land')
    data += wait('flagship landed','puerto', 5000)
    capacity = ('"ship base attribute (all): bsg hangar service capacity" == 2000',
                '"ship attribute (all): bsg hangar service capacity" == 1000')
    data += condition(f'"ship model (all): {prize}" == 1', f'"outfit (all installed): {ARGOS}" == 1', *capacity)
    config = args.out / case
    status, log = native(args, case, HARNESS.format(outfit=ARGOS) + setup + scenario(case, data), config=config)
    results = [report(args, case, ARGOS, prize, status, log)]
    if status == "PASS":
        resumed = case + "-reinicio"
        verify = (key("l") * 2 + condition('has "flagship landed"', 'has "balance captured prize"',
                  f'"ship model (all): {prize}" == 1', f'"outfit (all installed): {ARGOS}" == 1',
              'not "license: BSG Colonial Certificacion de escolta especial"', *capacity))
        status, log = native(args, resumed, scenario(resumed, verify), config=config)
        results.append(report(args, resumed, ARGOS, prize, status, log))
    return results


def transfer(args, record, build):
    """Traspasa por el stock nativo del taller y verifica el resultado al recargar."""
    case = "argos-traspaso"
    model = "Colonial Battlestar"
    recipient = "Cylon Basestar"
    incompatible_model = "Colonial Glaive"
    fleet_quantity = f'"outfit (all installed): {ARGOS}"'
    recipients = ((recipient, refit_outfits(args.repo, recipient, GRAV)), incompatible_model)
    exercise = (condition(f"{fleet_quantity} == 1") + key("s") + condition(f"{fleet_quantity} == 0")
                + key("Tab") + key("Right") + key("b")
                + condition(f"{fleet_quantity} == 1", amount(ARGOS, 0))
                + key("s") + condition(f"{fleet_quantity} == 0")
                + key("Right") + key("b") + condition(f"{fleet_quantity} == 0")
                + key("Return") + key("Left") + key("b")
                + condition(f"{fleet_quantity} == 1", amount(ARGOS, 0)) + key("Escape") + launch())
    config = args.out / case
    fixture = purchase_fixture(args.repo, case, record, build, model=model, removed=CONTROL,
                               escorts=recipients, extra=exercise)
    status, log = native(args, case, fixture, config=config)
    result = [report(args, case, ARGOS, f"{model} / {recipient} / {incompatible_model}", status, log)]
    if status == "PASS":
        resumed = case + "-reinicio"
        seq = (key("l") * 2 + condition(f"{fleet_quantity} == 1", amount(ARGOS, 0),
               f'"ship model (all): {recipient}" == 1', f'"ship model (all): {incompatible_model}" == 1'))
        status, log = native(args, resumed, scenario(resumed, seq), config=config)
        result.append(report(args, resumed, ARGOS, recipient, status, log))
    return result


def deck_cycles(args, side, record, build):
    """Ordena ciclos de cubierta en el motor oficial con daño ambiental acotado."""
    case = f"argos-ciclos-{side}"
    model, replaced, fighter, bays = CARRIERS[side]
    config = args.out / case
    fighters = f'"ship model (all): {fighter}" == 2'
    free_bays = '"flagship bays free: Fighter"'
    monitor = f'''
hazard "Balance Deck Exercise"
	period 1
	duration 2
	strength 1
	"constant strength"
	"system-wide"
	weapon
		piercing 1
		"hull damage" .12

system "{SYSTEM}"
	hazard "Balance Deck Exercise" 1
		to spawn
			has "balance daño cubierta"
'''

    def wait_for(label, command, requirement):
        return (step("input", f"command {command}") + step(f"label {label}")
                + step("apply", f'"balance reloj {label}" += 1')
                + step(f"branch {label}", f'"balance reloj {label}" < 1800', *requirement[0])
                + condition(*requirement[1]))

    def run_cycles(amount_cycles):
        exercise = condition(f'{free_bays} == {bays - 2}', fighters)
        for number in range(1, amount_cycles + 1):
            exercise += wait_for(f"lanzar{number}", "deploy",
                                 ([f'{free_bays} < {bays}'], [f'{free_bays} == {bays}', fighters]))
            exercise += (step("apply", 'set "balance daño cubierta"')
                         + step(f"label dano{number}") + step("apply", f'"balance reloj dano{number}" += 1')
                         + step(f"branch dano{number}", f'"balance reloj dano{number}" < 32')
                         + step("apply", 'clear "balance daño cubierta"'))
            exercise += wait_for(f"recoger{number}", "deploy",
                                 ([f'{free_bays} > {bays-2}'], [f'{free_bays} == {bays-2}', fighters]))
            exercise += step(f'debug "Ciclo de cubierta {number} verificado"')
        return exercise

    bought = f"{case}-preparacion"
    fixture = purchase_fixture(args.repo, bought, record, build, model=model, removed=replaced,
                               escorts=(fighter, fighter), extra=key("Escape") + launch())
    status, log = native(args, bought, fixture + monitor, config=config)
    results = [report(args, bought, ARGOS, model, status, log)]
    if status != "PASS":
        return results
    load = key("l") * 2 + condition(amount(ARGOS, 1), f'"flagship bays: Fighter" == {bays}') + launch()
    landing = (step("navigate", f'"travel destination" "{PORT}"')
               + wait_for("aterrizaje", "land", (['not "flagship landed"'], ['has "flagship landed"', fighters])))
    status, log = native(args, case, scenario(case, load + run_cycles(3) + landing), config=config)
    results.append(report(args, case, ARGOS, model, status, log))
    if status == "PASS":
        resumed = case + "-reinicio"
        status, log = native(args, resumed, scenario(resumed, load + run_cycles(1)), config=config)
        results.append(report(args, resumed, ARGOS, model, status, log))
    return results
