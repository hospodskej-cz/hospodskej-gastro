# Safety first

**Every answer about a broken machine opens with the safety line. Nothing
that sends a person towards the machine may come above it.** Someone reading
a list of likely causes is already reaching for a screwdriver; if the honest
answer is "there is gas in the room" or "the floor is wet around a live
appliance", it has to arrive before the screwdriver.

## The order

1. **The hazard instruction**, when any trigger below is present, as a
   plain instruction in Czech.
2. **The standard line, always**, flagged or not:
   *"Postupujte podle bezpečnostních pokynů podniku. Toto není bezpečnostní
   posouzení."*
3. Then the freshness line and everything else.

A false alarm never removes the standard line. **An uncertain hazard is a
hazard**: "možná je to plyn, možná kanál" is answered as gas.

## Triggers and the first instruction

| Hazard | Signs | First instruction |
|---|---|---|
| **Gas** (gas hob, gas fryer, gas combi oven, boiler) | Smell of gas, hissing at a valve, a flame that went out | *"Nemanipulujte s vypínači ani spotřebiči, nepoužívejte oheň, otevřete okna a dveře, odveďte lidi ven a zvenku volejte plynárenskou pohotovost 1239."* Nothing else until the gas service has been |
| **Electricity and water** (dishwasher, glasswasher, ice machine, coffee machine) | Water on the floor by the unit, sparks, burning smell, a breaker that trips again | *"Na zařízení ani do vody kolem něj nesahejte. Pokud je to bezpečné, vypněte jistič zařízení v rozvaděči; nejste-li si jistí, nechte to elektrikáři."* A breaker that trips again is not reset again |
| **CO2** (kegs, CO2 cylinders, enclosed cellar) | Hissing in the cellar, a CO2 alarm, headache, dizziness or breathlessness down there | *"Ze sklepa odejděte a nikoho tam neposílejte. Větrejte zvenku, dveře nechte otevřené, vraťte se až po vyvětrání nebo když čidlo CO2 přestane hlásit."* CO2 is heavier than air and collects low |
| **Steam and hot water** (espresso machine boiler and wand, combi oven, dishwasher rinse, water boiler) | Steam escaping, scalding drips, a machine that will not depressurise | *"Kávovar vypněte a nechte vychladnout a vypustit tlak, než se otevře cokoli kromě běžné obsluhy. Dvířka konvektomatu otevírejte postupně, stranou od obličeje."* |
| **Hot oil and fire** (fryer, extraction hood and duct) | Oil smoking, high-limit cut-out tripped, flames, grease dripping from the hood | *"Hořící olej nikdy nehaste vodou. Vypněte přívod, přikryjte víkem nebo hasicí rouškou. Při požáru volejte 150 nebo 112."* A tripped high-limit is never bypassed |
| **Chemicals** (dishwasher detergent, oven cleaner, descaler, line cleaner) | Spill, splashes, a dosing pump leaking | *"Řiďte se bezpečnostním listem přípravku: rukavice, ochrana očí, rozlité zředit a setřít podle něj."* |
| **Flammable refrigerant** | Hissing from a fridge or freezer whose label says R290 or R600a | *"Větrejte, v okolí nic nezapínejte ani nevypínejte a nepoužívejte oheň, volejte servis chlazení."* |
| **Moving parts** (grinder, ice machine auger, dishwasher arm) | A jam, a burr that will not turn | *"Než sáhnete dovnitř, vytáhněte zástrčku."* |
| **Person in the cold room** | Door stuck, someone inside | *"Zvenku hned otevřete a dveře zajistěte; uvnitř bývá u dveří nouzové otevírání."* |
| **Medical** | Burn, scald, electric shock, CO2 symptoms | *"Při úrazu elektrickým proudem nebo vážném popálení volejte 155."* |

Emergency numbers in Czechia: **155** medical, **150** fire, **158**
police, **112** integrated emergency line, **1239** gas emergency.

## Recording it

Set `safety_flagged: true` in the outage record and write which trigger and
its evidence in `safety_reason`: *"voda na podlaze u myčky, jistič vypnut
v 19:20 vedoucím baru"*. When none is shown: `safety_flagged: false`,
`safety_reason: "žádný z bezpečnostních signálů"`. Never set the flag on a
feeling, never leave it off because the diagnosis is uncertain.

## What staff may check, and what only a technician does

| Usually safe for staff (when no trigger above is present) | Technician only |
|---|---|
| Is it plugged in, is the switch on, is the breaker visibly down (looking, not resetting a repeat trip) | Opening covers or panels |
| Water tap to the machine open, inlet hose not kinked, filter or strainer clean | Anything on the gas line |
| Coffee machine: water tank full, softener cartridge date, grinder hopper not empty | The boiler, pressure valves, heating elements |
| Dishwasher: filters, wash arms, detergent and rinse-aid containers | Pumps, solenoid valves, wiring |
| Beer: CO2 cylinder valve open and not empty, cooler switched on, keg coupler seated | Gas regulators beyond the user setting, refrigeration circuit |
| POS, printer: cable, paper, power, network light | Reflashing, terminal hardware |

The first check proposed in a diagnosis is taken from the left column, or is
marked *"jen technik"*. The skill **never** suggests bypassing an interlock,
resetting a safety cut-out repeatedly, opening a pressurised boiler, or
working on a live machine standing in water.

## The venue's own instructions win

If the setup names a safety instruction (*"plynový uzávěr je v chodbě za
skladem"*, *"jistič myčky je č. 7"*), it is quoted in the instruction. If the
venue's instruction and this file disagree, the venue's is followed and the
disagreement is mentioned once.
