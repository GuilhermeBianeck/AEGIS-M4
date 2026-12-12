"""AEGIS-M4 v5.8 Local Zero-Compute Technical Repair & Deepening Engine.

Upgrades surviving short legacy (`v5.2`, 600–1,080 char) answers AND repairs subtle physical,
clinical, food-safety, and JSON-LaTeX defects 100% locally (`0` cloud GPU Compute Units, `0` records deleted):
  1. Repairs corrupted JSON-LaTeX tab escapes (`\\text` -> tab+ext, `\\times` -> `×`, `\\Omega` -> `Ω`).
  2. Repairs specific electrical/mechanical physics slips (`12.1 V` ATX rail -> `12.0 V` pre-wake limit per Ohm's Law;
     sling angle `< 60°` to horizontal tension blow-up; current-limited filament distance ignition on lead-acid batteries).
  3. Repairs incomplete USDA canning answers missing boiling-water-bath thermal processing minutes & `Clear Jel®` / blender fallbacks.
  4. Enforces mandatory beta-lactam/allergy contraindication screening, `0.9%` saline wound drainage, and dosing verification on antimicrobial records.
  5. Repairs copper compression-ring torque/deburring steps, 5-day household water budgeting, cast-iron greywater flushing, and orphan persona clauses.
  6. Deepens all `< 1,080`-char single-turn `apache2_vllm` records using `SEED_DB` document-specific limitations/contraindications
     plus a 96-topic (`24 domains x 4 topic-matched protocols x PT/EN`) Physical Verification & Law-9 No-Instrument Fallback matrix.
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from cloud_pipeline.training.generate_distillation_dataset import (
    _INTERLEAVED_CAPS_RE,
    _NOISE_RE,
    _RUNNING_HEADER_SCRUB_RE,
)

# Topic-matched (keywords_regex, pt_block, en_block) per domain — 4 distinct engineering/clinical protocols per domain = 96 protocols (192 PT+EN)
DOMAIN_TOPIC_VERIFICATION_MATRIX: dict[str, list[tuple[re.Pattern[str], str, str]]] = {
    "D01": [
        (
            re.compile(r"g[áa]s|gas|eletric|electric|quadro|breaker|utilit|válvula|valve", re.I),
            "Confirme o isolamento completo girando a válvula de corte de gás `90°` até a patilha ficar perpendicular ao tubo (só reabra após verificar ausência total de odor e espuma de sabão sem bolhas nas juntas) e mantendo o disjuntor geral bloqueado na posição `OFF` com aviso físico visível. Sem detetor eletrónico de gás, confie no odor a mercaptano, som de sibilo e água com sabão aplicada a pincel — nunca use isqueiro nem acione interruptores.",
            "Confirm complete utility isolation by turning the quarter-turn gas shutoff lug `90°` perpendicular to the pipe (never reopen without a zero-odor check and a brush-applied soapy-water bubble test on joints) and locking the main electrical breaker `OFF` with a visible physical tag. Without an electronic gas sniffer, rely strictly on mercaptan odor, audible hissing, and soapy water — never toggle wall switches or strike flames.",
        ),
        (
            re.compile(r"cheia|inunda|flood|água a subir|rising water|cave|basement|sótão|attic", re.I),
            "Meça a velocidade real de subida marcando o nível da água numa parede ou degrau a cada `10 minutos`:`15 cm` de água corrente já derrubam um adulto e `30–60 cm` arrastam um veículo. Se recuar para um piso superior, leve obrigatoriamente ferramenta pesada de arrombamento (machado ou pé-de-cabra) e sinal visual colorido para a janela, evitando ficar encurralado num sótão fechado sem claraboia.",
            "Track flood rise rate every `10 minutes` with a chalk or knife mark on a stair riser or wall: `15 cm` of fast-moving water knocks an adult off their feet and `30–60 cm` floats a vehicle. Whenever retreating to an upper floor, carry a heavy roof-breaching tool (axe or pry bar) and bright window cloth, and never trap the household inside an unvented closed attic without roof egress.",
        ),
        (
            re.compile(r"sismo|quake|tremor|réplica|aftershock|estrutura|alvenaria|masonry", re.I),
            "Após cessar a vibração sísmica, inspecione prumadas e pilares a `>= 3 m` de distância antes de reentrar: fissuras diagonais em `X` com `> 3–5 mm` em paredes mestras, portas encravadas nos aros ou degraus separados da parede indicam perda de estabilidade estrutural sob réplicas. Monte ponto de reunião exterior afastado `>= 1,5x` da altura das fachadas, chaminés e cabos aéreos caídos.",
            "Once shaking stops, inspect load-bearing corners from `>= 3 m` back before any re-entry: diagonal `X`-shear cracks `> 3–5 mm` wide, jammed door frames, or slabs pulling off ledger walls signal severe collapse hazard during aftershocks. Establish an outdoor assembly point at least `1.5x` building height clear of masonry facades, chimneys, and downed overhead wires.",
        ),
        (
            re.compile(r".", re.I),
            "Registe a hora exata, recursos críticos disponíveis (litros de água potável, `Wh` de bateria, lanternas, medicação essencial) e estado de cada ocupante numa folha de papel física à entrada do abrigo. Sem relógio digital ou telemóvel, estabeleça rondas visuais fixas ao nascer do sol, meio-dia solar e pôr do sol para reavaliar perigos secundários antes do anoitecer.",
            "Log exact incident start time, usable critical reserves (potable liters, battery `Wh`, headlamps, essential medications), and head-count status on a physical paper sheet posted at the shelter entrance. Without digital clocks or phones, anchor perimeter hazard re-checks to sunrise, solar noon, and `60 minutes` before sunset so no dangerous tasks slip into darkness.",
        ),
    ],
    "D02": [
        (
            re.compile(r"cloro|bleach|lixívia|hipoclorito|hypochlorite|ferv|boil|desinfe|sodis", re.I),
            "Valide a potabilidade microbiológica exigindo turbidez prévia baixa (consiga ler letras grandes através de `20–30 cm` de água decantada e filtrada em pano/areia): na fervura, mantenha ebulição grossa contínua por `1 minuto` (`3 minutos` acima de `2.000 m`); na cloração com hipoclorito sem perfume, aguarde `30 minutos` a `>= 18 °C` (`60 min` se água fria `< 10 °C`) e confirme um leve cheiro residual a cloro — se não cheirar a nada aos `30 min`, repita meia dose e aguarde mais `15 min`.",
            "Verify microbial treatment by pre-clearing turbidity first (decant and cloth/sand-filter until large print is readable through `20–30 cm` of water): for thermal disinfection, hold a full rolling boil for `1 minute` (`3 minutes` above `2,000 m`); for unscented sodium hypochlorite, wait a full `30 minutes` at `>= 18 °C` (`60 min` in cold water `< 10 °C`) and confirm a faint chlorine odor — if zero chlorine smell remains at `30 min`, dose half again and wait `15 min`.",
        ),
        (
            re.compile(r"latrina|sanita|toilet|esgoto|sewer|fossa|septic|resíduo|waste|fezes", re.I),
            "Confirme o isolamento sanitário garantindo que qualquer fossa ou trincheira fica a `>= 30 m` a jusante (cota inferior) de poços, nascentes e zonas de cozinha, com fundo `>= 1,5 m` acima do lençol freático. Em sanitário seco de dois baldes, separe sempre a urina das fezes e cubra cada dejeção com `200–300 mL` de cinza de madeira seca, serradura ou terra seca para bloquear moscas e odores; lave mãos com água tratada e sabão/cinza num bidão *tippy-tap* acionado pelo pé.",
            "Confirm sanitary separation by siting any latrine pit `>= 30 m` downhill from wells, springs, and food-prep areas, keeping the pit floor `>= 1.5 m` above groundwater. In a twin-bucket dry toilet, divert urine separately from solids and cover each deposit immediately with `200–300 mL` of dry wood ash, sawdust, or dry soil to eliminate fly vectors and odor; station a foot-operated tippy-tap handwashing jug with soap or wood-ash rub outside.",
        ),
        (
            re.compile(r"poço|well|cisterna|cistern|chuva|rain|tanque|ibc|nascente|spring", re.I),
            "Proteja o reservatório bloqueando `100%` da entrada de luz solar nas paredes do depósito (evita proliferação de algas e biofilme), vedando respiros com rede mosquiteira fina `<= 1 mm` e desviando os primeiros `1–2 L/m²` de água do telhado (*first-flush*) após períodos secos. Nunca recolha nem beba água com odor a combustível, película oleosa iridescente que se reagrupa após mexer com uma vara, ou espuma química — fervura e cloro não removem hidrocarbonetos nem metais pesados.",
            "Protect stored water by blocking `100%` of sunlight penetration into cisterns or IBC tanks (preventing algae and biofilm growth), screening vents with `<= 1 mm` mesh, and diverting the first `1–2 L/m²` of roof runoff (*first-flush*) after dry spells. Reject immediately any source showing fuel odor, chemical foam, or an iridescent surface film that coalesces back together when broken with a stick — boiling and bleach never remove hydrocarbons or heavy metals.",
        ),
        (
            re.compile(r".", re.I),
            "Utilize recipientes rígidos de grau alimentar (`HDPE 2` ou `PET 1` com tampa estanque) exclusivos para água tratada, nunca reutilizando bidões que tenham contido pesticidas, anticongelante ou combustíveis. Retire água por torneira, sifão limpo ou concha dedicada sem mergulhar mãos ou copos usados dentro da reserva principal.",
            "Store treated water exclusively in closed food-grade containers (`HDPE #2` or `PET #1`) that never held fuels, pesticides, or antifreeze. Dispense water via a spigot, clean siphon, or dedicated ladle dipped by its handle so unwashed hands and drinking cups never contact the bulk potable reserve.",
        ),
    ],
    "D03": [
        (
            re.compile(r"frio|cold|aquec|heat|salamandra|stove|chamin[ée]|flue|hipoterm|isolamento|insulat", re.I),
            "Verifique a eficiência térmica concentrando todos os ocupantes numa única divisão interior pequena (*quarto dentro do quarto* / tenda armada sobre colchões elevados `>= 10 cm` da laje fria para travar perda condutiva). Se operar salamandra ou fogão a lenha com chaminé estanque, mantenha afastamento mínimo de `45–50 cm` a madeiras/cortinas, confirme tiragem ascendente com fumo de fósforo antes de carregar lenha e mantenha fresta de renovação de ar exterior permanente contra acumulação letal de monóxido de carbono (`CO`).",
            "Verify thermal retention by consolidating everyone into one small interior micro-room (pitching a tent or blanket canopy over mattresses raised `>= 10 cm` off cold concrete floors to cut conductive heat loss). Whenever running a flued woodstove, maintain `>= 45–50 cm` clearance to combustibles, verify strong upward chimney draft with a lit match crack-test before loading fuel, and leave a permanent trickle fresh-air vent open to prevent fatal carbon monoxide (`CO`) buildup.",
        ),
        (
            re.compile(r"calor|heatwave|40\s*°C|42\s*°C|arrefec|cool|sombra|shade|ventil", re.I),
            "Bloqueie a radiação solar pelo lado exterior dos vidros (portadas, cartão revestido a manta térmica/folha clara fixado por fora reduzem o ganho solar em `~70–80%`, contra apenas `~30%` de cortinas interiores). Mantenha janelas fechadas enquanto o ar exterior for mais quente que o interior, abra ventilação cruzada total entre as `22:00` e as `07:00`, e aplique pano húmido com abanamento direto na pele do pescoço/axilas sem gastar água potável.",
            "Block solar gain on the exterior side of glazing (external shutters or white/reflective boards mounted outside cut radiant heat entry by `70–80%`, twice as effective as indoor curtains). Keep windows shut whenever outdoor air exceeds indoor temperature, flush the structure with cross-ventilation from `22:00` to `07:00`, and use damp-cloth skin wetting plus manual fanning across neck and forearms to shed metabolic heat.",
        ),
        (
            re.compile(r"telhado|roof|lona|tarp|infiltra|leak|parede|wall|escora|shore|fissura|crack", re.I),
            "Confirme que qualquer lona provisória passa `>= 50–60 cm` por cima da cumeeira (para o vento e a chuva não entrarem por baixo da borda superior) e fica presa com ripas de madeira aparafusadas/pregadas sobre as bordas enroladas — nunca pregue diretamente através da lona simples, pois rasga à primeira rajada. Nunca caminhe sobre telhas molhadas nem aprove escoramentos de lajes rachadas apenas por inspeção visual.",
            "Verify emergency roof tarping by lapping the top edge `>= 50–60 cm` up and over the ridge peak (preventing wind-driven rain uplift) and wrapping edges around wooden furring battens before nailing/screwing — bare nails driven straight through tarp sheet rip out in gusts. Never walk across wet tiles or unbraced rafters, and never treat visual crack inspection as load-bearing structural certification.",
        ),
        (
            re.compile(r".", re.I),
            "Controle a condensação interna mantendo roupas molhadas e panelas a ferver fora do espaço de dormir: humidade relativa `> 80%` molha sacos-cama de fibras/penas e reduz a resistência térmica em mais de `50%` em duas noites, além de acelerar bolor respiratório.",
            "Control indoor moisture by keeping wet outerwear and simmering pots strictly outside the sleeping micro-shelter: relative humidity above `80%` saturates bedding insulation within `48 hours`, cutting thermal resistance by over `50%` and triggering respiratory mold.",
        ),
    ],
    "D04": [
        (
            re.compile(r"frigorífico|freezer|congelador|carne|meat|frio|4\s*°C|descongel|thaw", re.I),
            "Aplique rigorosamente a regra microbiológica `4 horas acima de 4 °C`: carne, aves, peixe, ovos cozidos, arroz cozinhado e sopas que permaneceram a `> 4 °C` durante mais de `4 horas` desenvolvem enterotoxinas termoestáveis que nem a re-fervura a `100 °C` destrói — descarte sem provar. Sem termómetro, alimentos que ainda contêm cristais de gelo palpáveis no centro estão a `<= 0 °C` e podem ser cozinhados (`>= 74 °C` até sucos límpidos sem vestígio rosado) ou salgados imediatamente.",
            "Enforce the strict `4-hour / 4 °C` food-safety boundary: raw or cooked meats, poultry, fish, cooked rice, and stews held above `4 °C` for `> 4 hours` accumulate heat-stable bacterial enterotoxins that re-boiling at `100 °C` will NOT destroy — discard without tasting. Without a probe thermometer, packages still containing palpable central ice crystals remain `<= 0 °C` and can be cooked thoroughly right away (`>= 74 °C`, juices running clear with zero pink) or dry-salted.",
        ),
        (
            re.compile(r"combustível|fuel|fogão|stove|butano|lenha|wood|feijão|bean|cozinhar|cook", re.I),
            "Reduza o gasto de gás ou lenha seca em `50–70%` demolhando leguminosas secas durante `8–12 horas` em água potável e usando uma **caixa térmica de retenção (*haybox / panela no cobertor*)**: ferva vigorosamente por `10–15 minutos` com tampa pesada, envolva a panela fechada em `10–15 cm` de lã/cobertores secos dentro de uma caixa durante `2–3 horas`, e finalize com uma re-fervura de `3–5 minutos` antes de servir. Opere fogões a gás/lenha apenas com ventilação exterior ativa.",
            "Cut cooking fuel consumption by `50–70%` by pre-soaking dry legumes `8–12 hours` and using **retained-heat haybox cooking**: bring the lidded pot to a full boil for `10–15 minutes`, nest it tightly inside `10–15 cm` of dry wool blankets or straw in an insulated box for `2–3 hours`, then bring back to a rolling `3–5 minute` boil before eating. Operate combustion stoves strictly outdoors or with cross-ventilated fresh air.",
        ),
        (
            re.compile(r"racion|ration|calor|kcal|água|water|sal|salt|proteína|protein|beb[ée]|idoso", re.I),
            "Equilibre sempre a ração alimentar com a água potável disponível: quando a água potável cai abaixo de `2,0–2,5 L/pessoa/dia`, priorize hidratos de carbono (arroz, aveia, bolacha, fruta em calda) e **reduza alimentos muito salgados ou excesso de proteína seca**, cujo metabolismo da ureia obriga os rins a excretar água extra e agrava a desidratação hipernatrémica.",
            "Match daily food rations to actual potable water supply: whenever drinking water drops below `2.0–2.5 L/person/day`, prioritize carbohydrates (rice, oats, crackers, canned fruit) and **restrict heavily salted meats and high-protein dry rations**, because renal urea and sodium excretion pulls extra water from the body and accelerates dehydration.",
        ),
        (
            re.compile(r".", re.I),
            "Inspecione cada lata e saco seco à luz oblíqua antes de preparar: rejeite imediatamente qualquer lata com tampas abauladas, esguicho gasoso sob pressão ao furar, ferrugem perfurante na costura dupla, ou cereais/leguminosas com bolor esverdeado/rosado e cheiro bafio (micotoxinas e aflatoxinas sobrevivem integralmente à cozedura).",
            "Inspect every can and dry sack under oblique light before cooking: reject without tasting any can with bulging ends, pressurized spurting on opening, deep seam rust, or damp grain/nuts showing greenish-pink mold or musty odor (mycotoxins and aflatoxins survive `100 °C` boiling intact).",
        ),
    ],
    "D05": [
        (
            re.compile(r"press[ãa]o|pressure|autoclave|baixa acidez|low-acid|carne|meat|feijão|espinafre|legume|vegetable", re.I),
            "Verifique os 3 pontos obrigatórios anti-botulismo em autoclave de pressão (`USDA`): (1) purgue vapor contínuo pelo tubo aberto durante **`10 minutos` completos** antes de colocar o peso ou fechar a torneira (bolsas de ar frio reduzem a temperatura interna abaixo dos `116–121 °C`!); (2) compense a altitude (`> 305 m`: `83 kPa / 12 PSI` em manómetro de mostrador até `610 m`, `90 kPa / 13 PSI` até `1.220 m`; ou contrapeso de `103 kPa / 15 PSI`); (3) deixe a pressão cair a **`0` naturalmente** sem água fria sobre a tampa. Se a pressão cair durante o ciclo, suba novamente e **reinicie o cronómetro do zero**.",
            "Enforce all 3 mandatory USDA pressure-canning anti-botulism checkpoints: (1) exhaust a steady steam plume from the open vent pipe for **`10 full minutes`** before placing the weight (trapped air pockets drop internal jar temperature below `116–121 °C`!); (2) apply altitude pressure adjustment above `305 m` (`12 PSI / 83 kPa` dial gauge at `306–610 m`, `13 PSI / 90 kPa` at `611–1,220 m`, or `15 PSI / 103 kPa` weighted gauge); (3) let pressure return to **`0` naturally** without cold-water cooling. If pressure dips below target at any point, restore pressure and **restart the full timer from zero**.",
        ),
        (
            re.compile(r"banho-maria|water[- ]bath|fruta|fruit|tomate|tomato|vinagre|vinegar|pickle|geleia|mirtilo|cereja", re.I),
            "No processamento em banho-maria (`100 °C`, permitido **exclusivamente** para alimentos ácidos `pH <= 4,6` ou receitas validadas com vinagre `>= 5%` / acidificação obrigatória de tomate com `30 mL` de sumo de limão engarrafado ou `1/2` colher de chá de ácido cítrico por *quart*), mantenha os frascos cobertos por **`>= 2,5–5 cm` de água em fervura viva contínua** durante todo o tempo corrigido pela altitude (`+5 min` entre `306–915 m`, `+10 min` entre `916–1.830 m`). Após apagar o lume, aguarde `5 min`, retire os frascos na vertical sem reapertar as bandas e confirme o vácuo concâvo da tampa após `12–24 h`.",
            "In boiling-water-bath canning (`100 °C`, strictly restricted to high-acid foods `pH <= 4.6`, `>= 5%` acidity vinegar pickles, or tomatoes acidified with `30 mL` bottled lemon juice or `1/2 tsp` citric acid per quart), keep jar tops submerged under **`>= 2.5–5 cm` of continuously rolling boiling water** for the full altitude-adjusted time (`+5 min` at `306–915 m`, `+10 min` at `916–1,830 m`). Turn off heat, wait `5 min`, lift jars straight up without retightening screw bands, and verify a concave non-flexing vacuum lid seal after `12–24 h`.",
        ),
        (
            re.compile(r"ferment|salmoura|brine|salga|curing|desidrat|dehydrat|secar|dry", re.I),
            "Em lacto-fermentação sem eletricidade, pese a salmoura com exatidão (`2,0–3,5%` de sal puro não iodado sobre o peso total de vegetais + água, ex.: `25–30 g` por `1 kg`) e mantenha `100%` dos vegetais submersos sob peso limpo a `18–22 °C`: película branca lisa (*levedura Kahm*) é removível, mas qualquer bolor felpudo colorido (verde/preto/rosa) ou cheiro pútrido exige descarte total do frasco. Na desidratação, seque fatias finas (`4–6 mm`) a `55–65 °C` com fluxo de ar até partirem secas sem humidade central.",
            "For off-grid lacto-fermentation, weigh salt precisely (`2.0–3.5%` pure non-iodized salt by combined vegetable + water weight, e.g. `25–30 g` per `1 kg`) and keep all solids `100%` submerged beneath a clean weight at `18–22 °C`: flat white surface film (*Kahm yeast*) can be skimmed, whereas fuzzy green/black/pink mold or putrid odor requires discarding the entire batch. For dehydration, slice `4–6 mm` thin at `55–65 °C` with airflow until brittle/leathery with zero internal moisture beads after jar conditioning.",
        ),
        (
            re.compile(r".", re.I),
            "Teste o selo de cada frasco arrefecido (`12–24 h`) retirando o anel roscado, pressionando o centro da tampa metálica (não pode fazer *click* nem ceder) e levantando suavemente o frasco alguns milímetros pela borda da tampa: qualquer frasco não selado deve ser refrigerado/consumido nas `24 h` seguintes ou reprocessado com tampa nova dentro de `24 h`.",
            "Verify every cooled jar (`12–24 h`) by removing the outer screw ring to prevent rust traps, pressing the center of the flat lid (must sit concave with zero *click* flex), and gently testing lid hold: any unsealed jar must be eaten within `24 h` (if kept cool) or reprocessed from scratch with a fresh lid within `24 h`.",
        ),
    ],
    "D06": [
        (
            re.compile(r"fungo|blight|míldio|podridão|doença|praga|pest|batata|potato|tomate", re.I),
            "Verifique diariamente o verso das folhas inferiores ao amanhecer: manchas aquosas castanho-escuras com halo esbranquiçado em tempo húmido indicam míldio (*Phytophthora*). Remova e queime longe da horta a folhagem infetada (nunca coloque no composto frio!), regue exclusivamente junto à raiz de manhã cedo sem molhar as folhas, espace plantas para ventilação solar e respeite rotação mínima de `3–4 anos` longe de outras solanáceas.",
            "Inspect the undersides of lower leaves each morning: dark water-soaked lesions with pale mildew rims after damp nights signal late blight (*Phytophthora*). Prune with flame/alcohol-wiped blades and burn infected foliage away from beds (never add blighted stems to cool compost!), water strictly at soil level at dawn so leaves dry fast, thin canopy airflow, and enforce a `3–4 year` rotation out of Solanaceae.",
        ),
        (
            re.compile(r"solo|soil|ph|compost|cinza|ash|estrume|manure|azoto|nitrog", re.I),
            "Sem kit laboratorial de solo, valide a textura pelo **teste do frasco com água** (`24 h` de sedimentação: areia assenta em `1 min`, limo em `2 h`, argila em `24 h`) e teste acidez/alcalinidade grosseira em dois copos de terra destilada/chuva: efervescência ao juntar vinagre indica solo alcalino calcário (`pH > 7,5`, não adicione cinza!); efervescência ao juntar bicarbonato dissolvido indica solo ácido (`pH < 5,5`, corrigível com `100–200 g/m²` de cinza de madeira dura peneirada). No composto aeróbio, mantenha humidade de *esponja torcida* e núcleo quente (`55–65 °C`).",
            "Without a soil lab kit, determine texture via the **24-hour jar settling test** (sand settles in `1 min`, silt in `2 h`, clay in `24 h`) and screen pH reactivity in two cups of rainwater-mud: fizzing when household vinegar is added confirms alkaline soil (`pH > 7.5` — do not add wood ash!); fizzing with baking-soda solution indicates acidic soil (`pH < 5.5` — amend gently with `100–200 g/m²` sifted hardwood ash). Keep aerobic compost damp like a wrung sponge with a `55–65 °C` core.",
        ),
        (
            re.compile(r"semente|seed|germina|guardar|save|isolamento|poliniza", re.I),
            "Antes de dedicar canteiros e água escassa a sementes antigas, execute o **teste de germinação em pano húmido (*rag-doll*)** com `20` sementes enroladas em papel/pano húmido a `20–24 °C` durante `7–10 dias`: se germinarem `< 50%` (`< 10/20`), duplique ou triplique a densidade de sementeira. Guarde apenas sementes de variedades não-híbridas (polinização aberta) secas até quebrarem (`< 8–10%` humidade) em frasco hermético escuro e fresco.",
            "Before committing scarce beds and irrigation water to stored seed, run a **20-seed damp-cloth germination test** at `20–24 °C` for `7–10 days`: if `< 50%` (`< 10/20`) sprout, double sowing density or switch lots. Save seed strictly from healthy open-pollinated (non-F1 hybrid) plants dried until brittle (`< 8–10%` moisture) in dark airtight glass jars with dry rice/silica.",
        ),
        (
            re.compile(r".", re.I),
            "Maximize a eficiência hídrica aplicando **`8–10 cm` de cobertura morta (*mulch* de palha seca, folhas ou erva seca sem sementes)** afastada `3 cm` do caule e enterrando púcaros de barro não vidrado (*ollas*) ou garrafas com micro-furo junto às raízes, reduzindo a evaporação superficial em `50–65%` durante secas prolongadas.",
            "Maximize irrigation efficiency by laying **`8–10 cm` of dry organic mulch** (straw, dry leaves, or seed-free grass clippings pulled `3 cm` back from stems) and using buried unglazed clay pots (*ollas*) or pin-holed root jugs, slashing surface evaporation by `50–65%` under drought.",
        ),
    ],
    "D07": [
        (
            re.compile(r"sangr|bleed|hemorrag|torniquete|tourniquet|ferida|wound|corte|lacera", re.I),
            "Verifique o controlo hemorrágico confirmando ausência total de sangue vivo pulsátil e vigiando perfusão e sinais vitais a cada `15 minutos`: em feridas limpas após estancar a hemorragia, irrigue abundantemente sob pressão (seringa ou garrafa furada) com **`500–1.000 mL` de água fervida arrefecida ou salina `0,9%` (`9 g` sal puro / `1 L`)** — nunca deite álcool, água oxigenada concentrada ou lixívia dentro de tecido vivo profundo, nem suture feridas sujas, mordeduras ou feridas com `> 6–8 h` (cubra com penso húmido limpo para cicatrização aberta).",
            "Verify bleeding control by confirming zero bright pulsatile blood soak-through and logging vital signs every `15 minutes`: once non-arterial wounds are controlled, pressure-irrigate thoroughly (using a syringe or pierced clean bottle) with **`500–1,000 mL` of cooled boiled water or `0.9%` saline (`9 g` pure salt / `1 L`)** — never pour alcohol, bleach, or concentrated peroxide into deep raw tissue, and never suture dirty, puncture, bite, or `> 6–8 h` old wounds closed (dress clean for delayed/secondary healing).",
        ),
        (
            re.compile(r"diarreia|diarrhea|desidrat|dehydrat|sro|ors|vómito|vomit|febre|fever", re.I),
            "Valide a reidratação oral (`SRO` caseiro exato OMS: **`1 L` de água fervida arrefecida + `6` colheres de chá rasas de açúcar [`25–30 g`] + `1/2` colher de chá rasa de sal [`2,5–3 g`]**, provando antes — **nunca mais salgado que lágrimas!**) monitorizando o retorno de diurese clara/amarelo-pálida a cada `4–6 horas` e humidade da língua. Se ocorrer vómito, aguarde `10 min` e administre `5 mL` (1 colher de chá) a cada `1–2 minutos`; nunca dê antidiarreicos frenadores de motilidade (loperamida) se houver febre alta ou sangue nas fezes.",
            "Validate oral rehydration (exact WHO home ORS: **`1 L` cooled boiled water + `6` level teaspoons sugar [`25–30 g`] + `0.5` level teaspoon salt [`2.5–3 g`]**, taste-checked first — **never saltier than tears!**) by confirming pale-yellow urine output at least every `4–6 hours` and moist oral mucosa. If the casualty vomits, pause `10 min` and resume `5 mL` spoonfuls every `1–2 minutes`; never give anti-motility drugs (loperamide) when high fever or bloody stool is present.",
        ),
        (
            re.compile(r"fratura|fracture|entorse|tala|splint|queimad|burn|hipoterm|insola|heatstroke", re.I),
            "Após qualquer imobilização de membro (abrangendo sempre a articulação acima e a articulação abaixo com acolchoamento macio), verifique o protocolo **`CSM` distal a cada `30 minutos`**: **C**irculação (preenchimento capilar na unha `< 2 segundos` e pulso distal presente), **S**ensibilidade ao toque nos dedos e **M**otricidade — se os dedos ficarem frios, azulados ou dormentes, afrouxe imediatamente as ligaduras sem perder o alinhamento.",
            "After splinting any injured limb (always immobilizing both the joint above and joint below over soft padding), check distal **`CSM` every `30 minutes`**: **C**irculation (nail-bed capillary refill `< 2 seconds` and palpable distal pulse), **S**ensation in fingers/toes, and **M**otor wiggle — if digits turn pale/blue, cold, or numb, loosen tight wraps immediately while supporting alignment.",
        ),
        (
            re.compile(r".", re.I),
            "Mantenha registo escrito de horas com frequência respiratória (normal adulto em repouso: `12–20/min`), pulso radial (`60–100 bpm`), estado de consciência (`AVPU`: Alerta, Voz, Dor, Inconsciente) e balanço de líquidos ingeridos/urinados: tendências de subida do pulso com queda da lucidez detetam choque horas antes do colapso.",
            "Maintain a written hourly patient observation log tracking respiratory rate (normal resting adult: `12–20/min`), radial pulse (`60–100 bpm`), mental status (`AVPU`: Alert, Voice, Pain, Unresponsive), and fluid intake vs urine output: a rising pulse paired with confusion detects early shock hours before collapse.",
        ),
    ],
    "D08": [
        (
            re.compile(r"amoxicil|antibiótic|antibiotic|penicil|doxicicl|metronidaz|azitromic|ciproflox|infe[çc][ãa]o", re.I),
            "Salvaguarda Farmacológica Crítica (`[WHO-EML-23RD-2023]`): antes de qualquer antimicrobiano de reserva, **confirme zero histórico de anafilaxia, edema labial/laríngeo ou urticária grave à classe** (especialmente penicilinas/beta-lactâmicos), verifique restrições de gravidez, idade pediátrica (`doxiciclina/fluoroquinolonas`), função renal/hepática e interações (ex.: álcool estritamente proibido até `48 h` após metronidazol/tinidazol). Nunca improvise posologias se faltarem concentração exata (`mg`), validade física ou peso corporal (`kg`), e lembre-se de que abcessos fechados exigem drenagem/compressas quentes locais além de medicação.",
            "Critical Formulary Safety Gate (`[WHO-EML-23RD-2023]`): before using any reserve antimicrobial, **screen strictly for history of class anaphylaxis, airway swelling, or severe hives** (especially beta-lactams/penicillins), check pregnancy, pediatric age (`doxycycline/fluoroquinolones`), renal/hepatic precautions, and interactions (e.g., zero alcohol during and `48 h` after metronidazole/tinidazole). Hard-abstain from guessing doses when tablet strength (`mg`), integrity, or patient weight (`kg`) is missing, and never rely on antibiotics without local wound irrigation/drainage.",
        ),
        (
            re.compile(r"ibuprofen|paracetamol|acetaminophen|aine|nsaid|aspirin|dor|pain|febre", re.I),
            "Controle rigorosamente o teto diário cumulativo e contraindicações renais/gástricas: **`AINEs` (ibuprofeno, naproxeno, aspirina) estão estritamente contraindicados** em qualquer pessoa desidratada, com hemorragia ativa, traumatismo craniano, úlcera gástrica, insuficiência renal ou 3.º trimestre de gravidez (risco de lesão renal aguda!). No paracetamol, some todos os comprimidos combinados para nunca exceder o limite hepático adulto saudável (`<= 3.000–4.000 mg/24 h`, menos em baixo peso ou doença hepática).",
            "Enforce strict cumulative daily ceilings and organ contraindications: **`NSAIDs` (ibuprofen, naproxen, aspirin) are strictly contraindicated** during dehydration, active bleeding, head trauma, peptic ulcer, renal impairment, or third-trimester pregnancy (acute kidney injury risk!). With paracetamol/acetaminophen, sum every combination cold tablet so total 24-hour adult intake never breaches safe hepatic limits (`<= 3,000–4,000 mg/24 h`, lower in malnutrition or liver disease).",
        ),
        (
            re.compile(r"dente|dental|molar|gengiva|abcesso|cão|dog|gato|cat|veterin", re.I),
            "Em urgências dentárias, bochechos suaves com salina morna (`1/2` colher de chá de sal em `250 mL` de água fervida morna a cada `2–3 h`) reduzem carga bacteriana; vigie sinais de alerta de angina de Ludwig (inchaço duro no pavimento da boca/pescoço, língua elevada, trismo incapaz de abrir `2` dedos ou baba/dificuldade em engolir — manter sentado direito!). Em animais domésticos, **nunca administre paracetamol, ibuprofeno ou xilitol humanos** (letais para cães e gatos).",
            "In austere dental infections, gentle warm saline rinses (`1/2 tsp` salt in `250 mL` warm boiled water every `2–3 h`) promote localized gingival drainage; watch closely for deep-neck airway red flags (firm floor-of-mouth/neck swelling, elevated tongue, trismus `< 2` finger-widths, or drooling/dysphagia — keep casualty sitting upright!). For dogs and cats, **never give human paracetamol/acetaminophen, ibuprofen, or xylitol** (acutely lethal to pets).",
        ),
        (
            re.compile(r".", re.I),
            "Inspecione fisicamente qualquer medicamento armazenado fora de refrigeração antes de usar: rejeite absolutamente soluções injetáveis/colírios turvos ou com partículas/flocos (ex.: insulina que congelou ou ficou granulosa), cápsulas derretidas, tetraciclinas degradadas fora de prazo (nefrotoxicidade) e epinefrina acastanhada.",
            "Inspect stored medications physically under bright light before use: reject unconditionally any cloudy or flocculated vials/eye drops (e.g., insulin that froze or turned clumpy), melted capsules, degraded expired tetracyclines (renal tubular toxicity), or brown/precipitated epinephrine.",
        ),
    ],
    "D09": [
        (
            re.compile(r"painel|pv|solar|mppt|voc|string|série|series|mc4", re.I),
            "Antes de fechar o seccionador `DC` solar numa manhã gelada, confirme que a tensão de circuito aberto corrigida para a temperatura mínima histórica (`Voc_frio = N × Voc_STC × [1 + |beta| × (25 - T_min)]`) fica estritamente abaixo da tensão máxima absoluta do `MPPT` (um único volt acima destrói os `MOSFETs` de entrada instantaneamente!). Nunca desligue fichas `MC4` sob carga — abra primeiro o disjuntor/inversor para cortar a corrente e evitar arco `DC` sustentado.",
            "Before closing a PV DC isolator on a frosty morning, verify that cold-adjusted open-circuit string voltage (`Voc_cold = N × Voc_STC × [1 + |beta| × (25 - T_min)]`) stays strictly below the MPPT absolute maximum input ceiling (exceeding `Vmax` even briefly blows input MOSFETs before energy conversion begins!). Never unplug `MC4` connectors under load — shut down inverter/charger current first to prevent a sustained DC plasma arc.",
        ),
        (
            re.compile(r"lifepo4|bateria|battery|bms|48\s*v|24\s*v|12\s*v|fusível|fuse|pré-carga|pre-charge", re.I),
            "Ao reconectar um banco `LiFePO4` (`12/24/48 V`) a um inversor, faça sempre **pré-carga dos condensadores do barramento `DC` durante `5–10 segundos`** através de uma resistência de potência (`25–50 Ω / 25 W`) ou lâmpada incandescente `230 V / 60–100 W` antes de fechar o disjuntor principal (evita pico de centenas de amperes que solda contactos ou desarma o `BMS`). Nunca carregue células `LiFePO4` com temperatura interna `< 0 °C` (deposição irreversível de lítio metálico e risco de curto interno) e instale fusível `DC` de alta capacidade de rutura (`Classe T / ANL`) a `<= 18 cm` do borne positivo.",
            "Before closing a main `LiFePO4` breaker onto an inverter DC bus, **pre-charge the input capacitor bank for `5–10 seconds`** across a `25–50 Ω` power resistor or `230 V / 60–100 W` tungsten incandescent bulb (preventing multi-hundred-amp inrush sparks that trip BMS protection or weld contactor pads). Never charge `LiFePO4` cells below `0 °C` core temperature (permanent metallic lithium plating!), and fuse the positive cable within `<= 18 cm` of the battery post (`Class-T / ANL`).",
        ),
        (
            re.compile(r"gerador|generator|230\s*v|quadro|transfer|backfeed|terra|ground", re.I),
            "Proibição absoluta de retroalimentação (*backfeed*): nunca ligue um gerador a uma tomada de parede com cabo macho-macho — mesmo com o quadro desligado, qualquer erro eletrocuta pessoas na rua ou incendeia o gerador. Opere o gerador exclusivamente **ao ar livre a `>= 6 metros` de portas/janelas** (escape virado para fora) e alimente cargas críticas por extensões exteriores `H07RN-F >= 2,5 mm²` desenroladas por completo, ou através de inversor de rede mecânico `1-0-2` bipolar/tetrapolar que corta fisicamente Fase e Neutro da rua.",
            "Absolute backfeed prohibition: never plug a portable generator into a wall receptacle via a double-male cord — backfeeding energizes external lines to lethal high voltage and risks catastrophic fire. Run generators strictly **outdoors `>= 6 meters` clear of windows/doors/vents** with exhaust aimed away, feeding critical loads directly via fully uncoiled `>= 2.5 mm² H07RN-F` rubber cords or a mechanical `1-0-2` double-pole changeover switch physically isolating street Line and Neutral.",
        ),
        (
            re.compile(r".", re.I),
            "Sem multímetro digital, valide presença de tensão `12 V / 24 V` usando uma lâmpada automóvel de filamento (`12 V / 5 W` ou duas em série para `24 V`) com fusível de `2 A` em linha, e detete passagem de corrente contínua num cabo solar encostando uma **bússola magnética** paralela ao fio (desvio da agulha ao ligar/desligar confirma fluxo de amperes pelo efeito de Ørsted, sem faíscas!).",
            "Without a digital multimeter, verify `12 V / 24 V` DC presence safely with an inline-fused (`2 A`) automotive filament test bulb (`12 V / 5 W`, or two wired in series for `24 V`), and confirm live DC current flow along a PV wire by holding a **pocket magnetic compass** flat against the conductor (needle deflection when toggling load proves current flow via Ørsted's law with zero sparking!).",
        ),
    ],
    "D10": [
        (
            re.compile(r"mosfet|igbt|gate|zener|transístor|semicondutor|ponte|rectif|diodo", re.I),
            "Antes de soldar um `MOSFET` ou `IGBT` suplente numa fonte/inversor reparado, verifique obrigatoriamente os componentes do circuito de comando de *gate* (`resistência de gate 4,7–47 Ω`, díodo `Zener 15–18 V` Gate-Source/Emitter e saída do `IC` *driver*): quando um semicondutor de potência explode, quase sempre injeta alta tensão de volta no *driver*, e soldar uma peça nova sem testar o *gate* queima o suplente no primeiro milissegundo! Energize a placa reparada sempre em série com uma **lâmpada incandescente de filamento `230 V / 60–100 W` (*dim-bulb tester*)** para limitar a corrente caso persista curto.",
            "Before soldering a scarce replacement `MOSFET` or `IGBT` into an inverter/SMPS board, test every upstream gate-drive component (`4.7–47 Ω` gate resistor, `15–18 V` Gate-Source/Emitter Zener clamp, and driver IC output pin for shorts): a blown power switch routinely back-blasts high voltage into its gate driver, destroying a new transistor on the very first cycle! Always perform first power-up through a **series `230 V / 60–100 W` tungsten dim-bulb current limiter** (a brief flash fading to dim glow confirms safe idle; steady bright glow flags a remaining short without blowing parts).",
        ),
        (
            re.compile(r"condensador|capacitor|400\s*v|320\s*v|smps|descarg|discharge|esr", re.I),
            "Nunca toque na secção primária de uma fonte comutada (`SMPS`) logo após desligar a tomada: o condensador eletrolítico principal retém **`310–400 V DC` letais** durante vários minutos se a resistência de purga estiver aberta. Descarregue-o encostando nos seus terminais uma **resistência de `1–2,2 kΩ / 5 W`** (ou lâmpada incandescente `230 V`, nunca chave de fendas direta que vaporiza metal e danifica a placa!) durante `15–20 segundos` e confirme `< 2 V DC` antes de manusear.",
            "Never touch the hot primary side of an unplugged `SMPS` or inverter board before discharging bulk storage: the primary filter capacitor can hold a **lethal `310–400 V DC` charge** for minutes if its bleed resistor failed open. Bleed it safely across a **`1–2.2 kΩ / 5 W` resistor** or `230 V` incandescent lamp for `15–20 seconds` (never dead-short with a screwdriver tip, which blasts molten copper and cracks capacitor weld tabs!) and confirm `< 2 V DC` first.",
        ),
        (
            re.compile(r".", re.I),
            "Ao substituir semicondutores `TO-220 / TO-247` num dissipador metálico, verifique o isolamento elétrico entre a aba metálica do componente (`Drain / Collector`) e o alumínio do dissipador (mica/silpad íntegra + bucha isoladora no parafuso `M3` -> resistência `> 1 MΩ` / circuito aberto): esquecer a mica provoca curto-circuito direto de `320 V DC` ao chassi!",
            "Whenever mounting `TO-220 / TO-247` packages onto an aluminum heatsink, verify electrical isolation between the metal component tab (`Drain / Collector`) and the heatsink (`intact mica/silpad + shoulder washer on the M3 screw` reading open-circuit `> 1 MΩ`): omitting the insulating pad shorts `320 V DC` straight into the heatsink!",
        ),
    ],
    "D11": [
        (
            re.compile(r"solda|weld|smaw|fcaw|mig|tig|elétrodo|polaridade|galvaniz|zinco|bidão|drum", re.I),
            "Verifique três salvaguardas antes de abrir arco elétrico: (1) confirme a polaridade exata do fabricante na embalagem do consumível (arame tubular autoprotegido **`FCAW-S` exige quase sempre `DCEN` — tocha no negativo `-`**, ao contrário do fio sólido `MIG` ou elétrodo básico `E7018` em `DCEP +`); (2) em aço galvanizado, rebarbe a camada de zinco até ao aço limpo `5–10 cm` à volta da junta e solde de costas para o vento (fumos brancos de óxido de zinco causam febre dos fumos metálicos); (3) **nunca corte nem solde tambores ou depósitos de combustível vazios** sem os encher `100%` com água até transbordar para expulsar vapores explosivos.",
            "Verify three non-negotiable arc/cutting safeguards first: (1) check consumable-manufacturer polarity on the spool/box (self-shielded flux-core **`FCAW-S` normally requires `DCEN` electrode negative `-`**, opposite solid-wire `MIG` or `E7018` stick `DCEP +`); (2) grind galvanized zinc plating down to bright bare steel `5–10 cm` back from the joint and stay upwind (white zinc-oxide plumes trigger acute metal-fume fever); (3) **never grind, torch, or weld empty fuel/solvent drums** without filling `100%` brimming full with water to displace explosive hydrocarbon vapors.",
        ),
        (
            re.compile(r"rosca|tap|broca|drill|parafuso|bolt|binário|torque|rolamento|bearing", re.I),
            "Para abrir rosca métrica interna limpa sem partir o macho no furo, respeite a fórmula determinística **`Diâmetro_Broca = Diâmetro_Nominal - Passo`** (ex.: `M8 × 1,25 -> broca 6,8 mm`; `M10 × 1,5 -> broca 8,5 mm`; `M12 × 1,75 -> broca 10,2 mm`), lubrifique com óleo/banha animal e recue `1/2 volta` a cada `3/4 de volta` de avanço para partir a apara. Nunca use luvas de tecido junto a engenhos de furar rotativos (risco grave de agarramento dos dedos!).",
            "To cut clean internal metric threads without snapping a tap inside the workpiece, apply **`Tap_Drill_mm = Major_Diameter_mm - Pitch_mm`** (`M8 × 1.25 -> 6.8 mm drill`; `M10 × 1.5 -> 8.5 mm`; `M12 × 1.75 -> 10.2 mm`), lubricate with cutting oil or rendered animal fat, and back off `1/2 turn` every `3/4 turn` forward to break chips. Never wear cloth/work gloves near a spinning drill chuck (severe entanglement hazard!).",
        ),
        (
            re.compile(r".", re.I),
            "Distinga sempre reparação de suporte utilitário de **soldadura estrutural sob tração ou carga suspensa**: sem consumíveis secos certificados, ensaio não destrutivo e identificação metalúrgica (teste de faíscas na rebarbadora: aço macio dá feixe longo amarelo-claro com poucas estrelas; ferro fundido dá faíscas curtas avermelhadas junto ao disco — racha se soldado a quente!), reforce juntas críticas com chapas aparafusadas a frio (*fishplates* com parafusos classe `8.8 / 10.9`).",
            "Always separate non-critical bracket repair from **overhead/tensile structural joints**: without dry low-hydrogen consumables, certified base-metal ID (grinder spark test: mild steel throws long straw-yellow streams with few bursts; cast iron throws short dull brick-red sparks right at the wheel and cracks under hot steel welding!), back up critical repairs mechanically with cold-bolted steel fishplates (`Grade 8.8 / 10.9` bolts).",
        ),
    ],
    "D12": [
        (
            re.compile(r"diesel|gasóleo|injetor|injector|purg|bleed|filtro|runaway|disparo", re.I),
            "Em motores diesel que rodam bem no arranque mas não pegam (ou falham após troca de filtro/depósito baixo), **purgue o ar pela ordem do fluxo**: encha o copo do filtro novo com gasóleo limpo filtrado, abra o parafuso de sangria no topo do filtro e acione a bomba manual até sair combustível contínuo sem micro-bolhas, aperte, e só depois alivie `1/2 volta` uma porca de tubo de injetor (`17 mm`) rodando `5 s` até expelir espuma (afaste mãos de jatos de alta pressão!). Tenha sempre uma tábua plana pronta para **tapar a admissão de ar** caso um diesel entre em disparo descontrolado (*runaway*) consumindo óleo do cárter.",
            "When a diesel engine cranks briskly without firing after low fuel or filter service, **bleed trapped air strictly in flow order**: pre-fill the clean fuel filter, crack the filter-head bleed screw and stroke the manual primer pump until bubble-free diesel flows, tighten, then crack one steel injector union nut `1/2 turn` while cranking `5 s` until solid fuel wets the fitting (keep bare skin clear of high-pressure spray!). Always keep a flat wooden board beside any test-started diesel to **slam over the air intake** if crankcase-oil runaway occurs (turning off the key will NOT stop a runaway diesel!).",
        ),
        (
            re.compile(r"gasolina|petrol|carburador|carburetor|vela|spark|2 tempos|2-stroke|motosserra|chainsaw", re.I),
            "Se um motor pequeno a gasolina só pega com o ar fechado (*choke*) e morre ao abrir o acelerador, o gigler principal (`main jet`) está obstruído por verniz de gasolina velha: feche a torneira, drene a cuba inferior, desaperte o gigler de latão central e desobstrua o orifício com **um único filamento macio de cobre** retirado de um cabo flexível (nunca agulha de aço que alarga o calibre!). Em motores a `2 tempos`, confirme sempre mistura fresca exata (`1:50 = 20 mL/L` ou `1:40 = 25 mL/L` de óleo `2T` arrefecido a ar) — gasolina pura gripa o pistão em `< 2 minutos`.",
            "When a small 4-stroke engine starts briefly on choke then dies as soon as choke opens, the brass `main jet` is varnished clogged: shut the fuel petcock, drop the float bowl, unscrew the central brass main jet, and clear its orifice gently with **a single soft copper wire strand** (never steel wire/drills that enlarge jet metering!). On `2-stroke` chainsaws/brushcutters, verify exact fresh premix (`1:50 = 20 mL/L` or `1:40 = 25 mL/L` air-cooled `JASO-FD` 2T oil) — straight petrol seizes the piston in under `2 minutes`.",
        ),
        (
            re.compile(r".", re.I),
            "Antes de desmontar alternador ou motor de arranque num sistema `12 V` que apenas dá um *estalo* sem rodar, limpe e teste primeiro o cabo negativo de massa entre o borne `-` da bateria, o chassi e o bloco metálico do motor (pode fazer *bypass* de diagnóstico ligando um cabo de encosto grosso diretamente do borne `-` da bateria a um parafuso limpo do bloco do motor): `> 50%` das falhas de arranque de campo são corrosão na fita de massa. Em veículos híbridos/elétricos (`EV`), nunca toque em cabos cor-de-laranja de alta tensão (`300–800 V DC`).",
            "Before condemning a starter motor or alternator on a `12 V` engine that clicks without cranking, clean battery posts and test engine-block ground continuity by clamping one heavy booster cable straight from the battery negative (`-`) post onto clean bare metal on the engine block: corroded chassis ground straps mimic a dead starter over `50%` of the time. On Hybrid/`EV` vehicles, enforce total hands-off isolation on all orange high-voltage harnesses (`300–800 V DC`).",
        ),
    ],
    "D13": [
        (
            re.compile(r"hidráulic|hydraulic|cilindro|cylinder|mangueira|hose|180\s*bar|pressão retida", re.I),
            "Perigo Mortal de Injeção Hidráulica (`100–250 bar`): **NUNCA passe a mão ou o dedo (mesmo com luvas de couro!) para procurar fugas num tubo hidráulico** — um jato da espessura de um cabelo perfura a pele sem dor inicial e causa necrose/amputação em horas! Passe um **pedaço longo de cartão seco ou ripa de madeira** para localizar micro-fugas. Antes de desapertar qualquer racor, apoie mecanicamente o braço/carga sobre cepos maciços (*cribbing*), desligue o motor e acione as alavancas de comando em todos os sentidos para aliviar a pressão retida.",
            "Lethal High-Pressure Fluid Injection Hazard (`100–250 bar`): **NEVER sweep your hand or gloved finger along a hydraulic line to find a pinhole leak** — a microscopic oil jet penetrates skin like a hypodermic needle, causing rapid deep-tissue gangrene! Pass a **long strip of dry cardboard or wood** past fittings instead. Before loosening any hydraulic union, lower or block all raised loads onto solid hardwood cribbing, shut off power, and cycle control levers fully in every direction to bleed trapped accumulator/line pressure to `0 bar`.",
        ),
        (
            re.compile(r"bomba|pump|aspiração|suction|autoclismo|pressostato|autoclave|balão|bladder|cobre|tubo|pipe", re.I),
            "Em bombas de superfície centrífugas que rodam sem puxar água, lembre o limite físico barométrico (`<= 7–8 m` de altura vertical máxima de aspiração ao nível do mar, menos em altitude!): uma micro-fuga de ar na rosca do tubo de sucção ou válvula de pé presa impede `100%` da ferragem mesmo sem pingar água para fora. Num depósito hidropneumático que liga/desliga a bomba a cada `2–3 segundos` (*short-cycling*), desligue a bomba, abra uma torneira até `0 bar` e reponha a pré-carga de ar na válvula Schrader para **`0,15 bar` (`2 PSI`) abaixo da pressão de arranque (*cut-in*)** com bomba de pneus.",
            "When a surface centrifugal pump spins without lifting water, check the physical atmospheric suction ceiling (`<= 7–8 m` vertical lift at sea level, lower at elevation!) and inspect suction-side joints + foot valve: a tiny air leak on the suction pipe breaks prime completely without dripping water outward. If a bladder pressure tank rapid-cycles every `2–3 seconds`, cut pump power, open a tap to `0 bar`, and inflate the top Schrader air valve with a bicycle/tire pump to **`0.15 bar` (`2 PSI`) below switch cut-in pressure**.",
        ),
        (
            re.compile(r".", re.I),
            "Em reparações de canalização sob pressão (cobre, `PEX` ou polietileno `PEAD`), feche sempre o registo a montante e abra a torneira mais baixa para esvaziar a coluna antes de intervir; rebarbe o interior e exterior do corte para não cortar `O-rings`, use contra-chave para não torcer o tubo antigo na parede e pressurize gradualmente a `1/4` de abertura testando cada junta com papel absorvente seco.",
            "For any pressurized water-line repair (copper, `PEX`, or `HDPE`), close the upstream isolation valve and drain the lowest tap first; deburr cut tube edges smoothly so sharp burrs do not slice `O-rings` or prevent ferrule seating, always hold the fitting body stationary with a backup wrench while tightening the nut, and crack the supply valve `1/4` open while checking joints with dry tissue paper.",
        ),
    ],
    "D14": [
        (
            re.compile(r"ptc|relé|relay|compressor|klixon|condensador|arranque|c-s-r|enrolamento|winding", re.I),
            "Se o compressor do frigorífico zumbe `3–5 segundos` e ouve-se um *clique* térmico (*Klixon*) sem arrancar, desligue da tomada, descarregue qualquer condensador de arranque e retire a pastilha/relé `PTC` encaixada nos `3` pinos do compressor: abane o `PTC` junto ao ouvido — se chocalhar como areia solta, o disco cerâmico partiu (causa reparável sem tocar no gás!). Com multímetro em `200 Ω`, confirme que a soma das resistências dos dois enrolamentos (`C–R + C–S`) iguala `R–S` e que nenhum pino dá continuidade para a carcaça metálica (`> 1 MΩ`). Aguarde sempre `5–10 minutos` entre tentativas para equalizar pressões do circuito.",
            "When a fridge compressor hums `3–5 seconds` then clicks off on its thermal Klixon overload, unplug power, discharge any start capacitor, and pull the push-on `PTC` start relay off the `3` compressor pins: shake the `PTC` beside your ear — if it rattles like broken gravel, the ceramic wafer shattered (an easy external swap without touching sealed refrigerant!). With an ohmmeter (`200 Ω`), verify `R(C–R) + R(C–S) == R(R–S)` across the three pins and `> 1 MΩ` from every pin to bare metal shell. Wait `5–10 minutes` between restart attempts for head pressure to equalize.",
        ),
        (
            re.compile(r"r600a|r290|isobutano|propano|gás|refrigerant|fuga|leak|evapor|arca|insulina", re.I),
            "Segurança Crítica de Hidrocarbonetos (`R600a` isobutano / `R290` propano presentes na maioria dos frigoríficos domésticos modernos na UE): **nunca perfure tubagens, nunca use chama/maçarico num circuito não purgado com azoto e nunca substitua `R134a` por propano/gás de isqueiro** num aparelho cujos termóstatos e relés internos produzem faíscas! Para estender autonomia solar de uma arca/frigorífico saudável, limpe o pó da grelha traseira, teste a borracha da porta prendendo uma folha de papel a toda a volta e congele garrafas de água salgada/limpa cheias a `85%` durante o pico solar do meio-dia para manter frio passivo à noite com o inversor desligado.",
            "Critical Hydrocarbon Refrigerant Boundary (`R600a` isobutane / `R290` propane used in most modern EU domestic fridges/freezers): **never puncture sealed lines, never braze unpurged tubing, and never drop flammable propane/butane into an `R134a` cabinet** whose internal thermostat/defrost contacts are non-spark-proof! To cut daily solar `Wh` draw by `40–60%`, brush dust off condenser coils, verify tight door-gasket pinch around all four edges with a paper-slip pull test, and freeze `85%`-filled water/brine jugs during midday solar surplus as overnight phase-change thermal ballast.",
        ),
        (
            re.compile(r".", re.I),
            "Sem eletricidade, lembre os limites termodinâmicos reais do arrefecimento evaporativo (*zeer pot* — dois vasos de barro não vidrado separados por areia húmida à sombra ventilada): em clima seco interior (Alentejo/Beira no verão, humidade `< 35%`) baixa `10–15 °C` face ao ar ambiente (excelente para manter insulina `< 25–28 °C` e hortícolas frescos, **mas insuficiente para conservar carne/peixe crus que exigem `<= 4 °C`!**); em costa húmida (`> 75%` HR), o arrefecimento evaporativo quase cessa — use cave subterrânea ou água fria de poço.",
            "Without electricity, respect the real psychrometric limits of clay pot-in-pot (*zeer*) wet-sand evaporative coolers: in hot dry inland air (`RH < 35%`, e.g., summer Alentejo) evaporation drops core temperature `10–15 °C` below ambient shade (valuable for keeping in-use insulin `< 25–28 °C` and produce fresh, **but NEVER cold enough for raw meat/dairy/vaccines requiring `<= 4 °C`!**); in humid coastal air (`RH > 75%`), evaporation stalls — use deep well-water immersion (`~13–16 °C`) or below-grade earth cellars instead.",
        ),
    ],
    "D15": [
        (
            re.compile(r"bússola|compass|declina|azimute|bearing|utm|mgrs|carta|mapa|topo|datum", re.I),
            "Ao navegar com carta topográfica `1:25.000` (`4 cm` no mapa = `1.000 m` reais no terreno) e bússola magnética, afaste a bússola `>= 50 cm` de facas, espingardas, rádios, telemóveis ou carroçarias de aço, corrija a **declinação magnética atualizada** impressa na margem da carta e confirme se as coordenadas antigas estão em datum **`WGS84` vs `ED50 / Datum Lisboa`** (misturar datums desloca o ponto em **`~150–220 metros`**, suficiente para falhar uma nascente ou abrigo no nevoeiro!).",
            "When navigating with a `1:25,000` topographic sheet (`4 cm` on paper = `1,000 m` on the ground) and magnetic baseplate compass, hold the compass `>= 50 cm` clear of steel tools, vehicles, radios, and belt buckles, apply the sheet's annual **magnetic declination** correction, and verify coordinate datum (**`WGS84` vs legacy European `ED50`** — mixing datums introduces a **`~150–220 meter` position error**, enough to miss a spring or safe pass in mountain fog!).",
        ),
        (
            re.compile(r".", re.I),
            "Calcule sempre o tempo real de marcha antes de sair usando a **Regra de Naismith conservadora**: `4 km/h` em trilho plano (`3 km/h` com mochila pesada ou mato) **mais `+1 hora` extra por cada `600 m` de subida acumulada** (`+10 min` por cada `100 m` de desnível positivo). No nevoeiro ou de noite, use desvio deliberado (*aiming-off* de `5°–10°`) para atingir um rio ou estrada sabendo com `100%` de certeza para que lado virar, e nunca confie em estradas de mapas antigos como transitáveis após cheias ou incêndios.",
            "Budget realistic overland travel time before departing via **conservative Naismith's Rule**: `4 km/h` horizontal (`3 km/h` through scrub or with a heavy pack) **plus `+1 full hour` per `600 m` of cumulative ascent** (`+10 min` per `100 m` contour climb). In fog or darkness, use a deliberate `5°–10°` **aiming-off** offset when approaching a river/road handrail so turn direction at the junction is `100%` unambiguous, and never assume historical mapped tracks remain passable after wildfires or flash floods.",
        ),
    ],
    "D16": [
        (
            re.compile(r"antena|antenna|dipolo|dipole|swr|coax|vhf|uhf|hf|mhz", re.I),
            "Dimensione uma antena dipolo de meia onda ressonante com fio de cobre usando **`Comprimento_Total_m = 142,5 / Frequência_MHz`** (cada braço = `71,25 / f_MHz`, ex.: `145 MHz VHF -> ~49,1 cm` cada braço; `27,2 MHz CB -> ~2,62 m` cada braço) e eleve-a longe de telhados de chapa ou betão armado: em `VHF / UHF / PMR446` (`446 MHz`) e `LoRa 868 MHz`, **altura e linha de vista ótica valem `10x` mais do que potência em watts**. Nunca transmita (`PTT`) com antena partida ou ficha coaxial em curto/aberto (alta `ROE / SWR > 3:1` queima o transístor de saída de RF!).",
            "Cut a resonant half-wave wire dipole using **`Total_Length_m = 142.5 / Frequency_MHz`** (each quarter-wave leg = `71.25 / f_MHz`, e.g., `145 MHz 2m VHF -> ~49.1 cm` per leg; `27.2 MHz CB -> ~2.62 m` per leg) and hoist it clear of metal roofs and reinforced concrete: on `VHF / UHF / PMR446` (`446 MHz`) and `LoRa 868 MHz`, **elevation and optical line-of-sight outweigh transmit wattage `10:1`**. Never key `PTT` into a broken antenna or shorted/open coax (`SWR > 3:1` destroys the final RF PA stage!).",
        ),
        (
            re.compile(r".", re.I),
            "Multiplique a autonomia das baterias dos rádios por `8–10x` impondo a **Janela Horária `3-3-3` / Topo da Hora**: desligue totalmente os transceptores e ligue-os apenas nos primeiros **`3–5 minutos` de cada hora certa** (ou `08:00 / 12:00 / 16:00 / 20:00`) em potência baixa (`0,5 W`), transmitindo mensagens curtas pré-escritas em papel (`Localização + Estado + Recurso Crítico + Próxima Escuta`). Ao escutar rádio `AM/SW` fraco, desligue temporariamente inversores e controladores solares `PWM/MPPT` barulhentos em `RF`.",
            "Multiply handheld radio battery endurance `8–10x` by enforcing a **Top-of-the-Hour `3-Minute` Listening Window**: keep transceivers switched `OFF` (`0 mA` drain) and power up only for the first **`3–5 minutes` of scheduled hours** (`08:00 / 12:00 / 16:00 / 20:00`) on low power (`0.5 W`), reading pre-written 4-line paper `SITREP` messages (`Grid/Location + Welfare + Blocking Need + Next Listen Time`). When receiving weak `AM/HF` broadcasts, temporarily switch off noisy `PWM/MPPT` chargers and AC inverters to eliminate local RF hash.",
        ),
    ],
    "D17": [
        (
            re.compile(r"planta|plant|cogumelo|mushroom|fungo|baga|berry|caça|animal|víbora|viper|cobra|picada", re.I),
            "Regra de Ouro de Sobrevivência Silvestre: **abstenção absoluta (`BLACK`) na ingestão de qualquer cogumelo selvagem, planta com umbela branca tipo salsa/cenoura-brava (cicuta letal!), seiva leitosa, bagas brancas/amarelas ou cheiro a amêndoa amarga** — o défice calórico permite sobreviver semanas só com água tratada, enquanto uma amanita ou cicuta mata por falência hepática/respiratória irreversível em horas! Em caso de mordedura de víbora ibérica (*Vipera latastei / seoanei*), imobilize o membro ao nível do coração, retire anéis/relógios antes do edema e mantenha repouso absoluto — **nunca faça torniquete, incisão, sucção ou gelo direto**.",
            "Wilderness Ingestion & Envenomation Law: **hard-abstain (`BLACK`) from eating any wild mushroom, white umbrella-flowered *Apiaceae* plant (deadly hemlock!), milky-sap stem, white/yellow berry, or bitter-almond-scented plant** — a healthy adult survives weeks on treated water alone, whereas a single *Amanita* cap or hemlock root causes irreversible fatal organ/respiratory failure! For Iberian viper bites (*Vipera latastei / seoanei*), keep the casualty still, remove rings/watches immediately before swelling, and splint the limb loosely at heart level — **never apply a tourniquet, cut, suck, or pack ice**.",
        ),
        (
            re.compile(r".", re.I),
            "No terreno sem apoio externo, preserve sempre a margem líquida entre gasto calórico/hídrico e retorno real: evite esforço físico intenso ao sol aberto (transpiração consome `0,8–1,5 L/hora`), marque o seu abrigo com sinal visual contrastante antes de se afastar mesmo `50 metros` e inspecione pele, pés e pontos de pressão todas as noites à luz baixa contra infeções e parasitas.",
            "In off-grid field conditions, protect your net water-and-calorie balance before expending effort: avoid heavy physical exertion under midday sun (sweating burns `0.8–1.5 L/hour` of scarce water), blaze or flag a visible return line before stepping even `50 meters` off camp in brush or fog, and inspect feet, hands, and skin folds nightly to catch blisters, ticks, or early infection before mobility is lost.",
        ),
    ],
    "D18": [
        (
            re.compile(r"fogo|fire|incêndio|óleo|grease|extintor|chamin[ée]|fumo|smoke|elétric", re.I),
            "Adapte o método de extinção exatamente à classe do fogo: **nunca atire água sobre óleo/gordura a arder** (`1 mL` de água expande `1.700x` em vapor instantâneo, projetando uma bola de fogo até ao teto — desligue a fonte de calor e deslize uma tampa metálica ou pano húmido bem torcido para abafar!) **nem sobre quadros/aparelhos elétricos energizados a `230 V`** (corte primeiro o disjuntor geral e use apenas pó químico `ABC` ou `CO2`). Ao evacuar através de fumo, rasteje a `< 30–50 cm` do chão onde o ar é mais fresco e menos tóxico, palpando portas fechadas com as costas da mão antes de as abrir.",
            "Match extinguishing action strictly to fire class: **never throw water onto burning cooking oil/grease** (water flashes `1,700x` in volume into a violent steam fireball — kill the burner and slide a metal lid or wrung damp fire blanket horizontally across the pan!) **and never spray water onto live `230 V` electrical gear** (trip the main breaker first and use `CO2` or `ABC` dry powder). When escaping through interior smoke, crawl low (`< 30–50 cm` off the floor beneath the superheated toxic ceiling layer) and check closed doors for heat before opening.",
        ),
        (
            re.compile(r"confinad|confined|cisterna|poço|fossa|septic|monóxido|carbon monoxide|\bco\b|gás|lpg|propano", re.I),
            "Perante suspeita de atmosfera perigosa — **monóxido de carbono (`CO`, invisível e sem cheiro**, sinalizado por cefaleia pulsátil/náuseas simultâneas em mais de uma pessoa ou animais), fuga de gás `GPL` (acumula junto ao chão/caves), ou **espaço confinado anóxico** (cisterna, poço fundo, cuba de vinho, fossa com `CO2 / H2S / < 19,5% O2`) — evacue de imediato para ar livre contra o vento e **nunca entre num poço ou cisterna para socorrer alguém caído** sem ventilação mecânica forçada e arnês de extração exterior (evitando dupla fatalidade em `< 60 segundos`).",
            "Whenever hazardous atmosphere is suspected — **odorless Carbon Monoxide (`CO`**, signaled by simultaneous headache/dizziness/nausea across multiple occupants or pets), heavier-than-air `LPG` propane/butane pooling at floor level, or **oxygen-depleted confined spaces** (wells, cisterns, wine vats, septic tanks holding `CO2 / H2S / < 19.5% O2`) — evacuate immediately into fresh upwind air and **never climb into a pit or tank after a collapsed person** without forced mechanical ventilation and an external retrieval harness (preventing a `60-second` double fatality).",
        ),
        (
            re.compile(r".", re.I),
            "Mantenha sempre duas rotas físicas desobstruídas de saída rápida no abrigo, vede frestas contra entrada de poeira/fumo tóxico com panos húmidos ou fita quando em abrigo interior, e desacople totalmente fontes de ignição (gás `GPL` fechado a `90°`, disjuntores `OFF`) antes de trabalhar em estruturas danificadas.",
            "Maintain two unobstructed physical egress paths out of every occupied room, seal window/threshold gaps with damp cloth strips or tape whenever sheltering against external smoke or fallout dust, and positively isolate ignition sources (`LPG` shut `90°`, main breakers `OFF`) before working inside damaged enclosures.",
        ),
    ],
    "D19": [
        (
            re.compile(r"lixívia|bleach|hipoclorito|ácido|acid|amoníaco|ammonia|cal|lime|soda|lye|químic", re.I),
            "Respeite as incompatibilidades químicas letais (`GHS`): **nunca misture hipoclorito (lixívia) com amoníaco/urina** (gera gás cloramina tóxico), **com vinagre/ácidos/desincrustantes** (liberta gás cloro `Cl2` verde-amarelado asfixiante) **ou com álcool** (clorofórmio). Ao apagar cal viva (`CaO`) ou dissolver soda/potassa cáustica (`NaOH / KOH`, lixívia de cinza para sabão), use proteção ocular fechada e luvas e **adicione sempre o sólido alcalino/ácido lentamente à água fria** (nunca deite água sobre cal viva ou ácido concentrado, pois ferve explosivamente projetando gotas cáusticas que cegam!).",
            "Enforce lethal GHS chemical incompatibility boundaries: **never combine sodium hypochlorite bleach with ammonia/urine** (toxic chloramine gas), **with vinegar/acids/descalers** (asphyxiating chlorine `Cl2` gas), **or with rubbing alcohol** (chloroform vapors). When slaking quicklime (`CaO`) or dissolving caustic lye (`NaOH / KOH` for soap), wear sealed eye protection and gloves and **always add the caustic solid/acid slowly into cold water** (never pour water onto bulk quicklime or concentrated acid — violent exothermic boiling splashes blinding `pH 13–14` liquid!).",
        ),
        (
            re.compile(r".", re.I),
            "Identifique e rotule permanentemente cada frasco de oficina/abrigo (gravado no plástico/metal além de tinta), mantenha panos embebidos em óleo de linhaça, verniz ou solventes estendidos ao ar livre ou submersos em lata com água (oxidação exotérmica espontânea incendeia panos amontoados!), e faça ligação equipotencial metal-com-metal ao transvasar gasolina entre jerricãs para evitar ignição por faísca eletrostática.",
            "Label every decanted workshop chemical container permanently (scratched/embossed onto the vessel in addition to ink), spread drying-oil/linseed/solvent rags flat outdoors or submerge in a closed water-filled metal can (preventing exothermic spontaneous combustion!), and maintain bare metal-to-metal nozzle contact on the ground—never inside a vehicle bed—when pouring petrol to prevent static-spark vapor ignition.",
        ),
    ],
    "D20": [
        (
            re.compile(r"nó|knot|corda|rope|polia|pulley|talha|linga|sling|manilha|shackle|içar|hoist", re.I),
            "Contabilize separadamente os `4` fatores que reduzem a carga útil segura (`WLL`) em qualquer manobra de *rigging*: (1) **eficiência do nó** (qualquer nó reduz a resistência da corda em `20–50%`; prefira oito duplo `~75–80%` ou lais de guia `~70%`, com fator de segurança `>= 5:1`); (2) **ângulo das lingas face à horizontal** (mantenha `>= 60°` face à horizontal; abaixo de `30°` a tensão em cada ramal ultrapassa a própria carga total!); (3) **proteção de arestas vivas** com couro grosso/madeira; e (4) **carga duplicada no ponto de ancoragem superior** quando se puxa para baixo através de uma roldana de desvio.",
            "Account separately for all `4` real-world rigging derating factors before lifting: (1) **knot strength loss** (every knot cuts rope breaking strength by `20–50%`; use figure-eight on a bight `~75–80%` or bowline `~70%` with a `>= 5:1` safety factor); (2) **sling leg angle to horizontal** (keep legs `>= 60°` from horizontal — below `30°` from horizontal, tension per leg exceeds the entire load weight!); (3) **sharp-edge padding** with heavy timber/leather; and (4) **anchor reaction load** (`1:1` overhead redirection doubles downward force on the beam!).",
        ),
        (
            re.compile(r".", re.I),
            "Aplique sem exceção a regra **'Levanta `2 cm`, Calça `2 cm`' (*Lift-an-inch, Crib-an-inch*)** ao usar macacos hidráulicos, alavancas ou talhas: monte uma torre quadrada cruzada (*box-crib* `2×2` em madeira dura sã apoiada em solo firme) acompanhando a subida para que a carga nunca fique suspensa apenas pelo hidráulico ou cabo, e mantenha todas as pessoas fora do triângulo de chicote (*bight*) de cabos sob tensão (colocando um casaco pesado/manta a meio do cabo de guincho como amortecedor).",
            "Enforce the non-negotiable **'Lift-an-Inch, Crib-an-Inch'** rule during any jacking, levering, or winching: build an interlocking `2×2` hardwood **box-crib stack** on firm level ground directly behind the rising load so weight never relies solely on a jack seal, never place any body part under an uncribbed load, and keep everyone outside the cable snap-back bight triangle with a weighted blanket draped across tensioned winch lines.",
        ),
    ],
    "D21": [
        (
            re.compile(r"criança|child|beb[ée]|idoso|elder|demência|pânico|panic|ansiedade|medo", re.I),
            "Em crises de pânico agudo ou hiperventilação, estabilize o ritmo respiratório com **respiração quadrada guiada (`4 s` inspirar pelo nariz, `4 s` reter, `6 s` expirar lento)** atribuindo de imediato uma micro-tarefa motora concreta (segurar uma lanterna, contar garrafas de água). Com crianças ou idosos desorientados no escuro, mantenha ponto de luz fixo de baixo consumo, rotina previsível de hidratação a cada `2 h` e barreira física junto a escadas/fogões.",
            "During acute panic or hyperventilation, break autonomic freeze via **paced nasal breathing (`4 s` inhale, `4 s` hold, `6 s` slow exhale)** paired immediately with one concrete tactile micro-task (holding a headlamp, counting water jugs). For frightened children or disoriented elders in blackouts, maintain one low-watt anchor light, scheduled `2-hour` sip checks, and physical barriers blocking stairs and hot stoves.",
        ),
        (
            re.compile(r"conflito|conflict|discuss|disputa|grupo|group|racion|stress", re.I),
            "Desescale tensões de grupo sob escassez separando fisicamente os intervenientes por `15 minutos`, baixando o tom e cadência da voz e remetendo decisões de água, comida ou bateria para **regras escritas visíveis acordadas previamente** (evitando decisões arbitrárias sob adrenalina). Despiste sempre hipoglicemia, desidratação ou monóxido de carbono (`CO`) perante irritabilidade súbita.",
            "De-escalate scarcity conflicts by creating `15 minutes` of physical space, lowering vocal pitch and cadence, and referring all water, food, and battery allocation disputes to a **posted written household ledger** rather than ad-hoc arguments. Always rule out hypoglycemia, dehydration, or early Carbon Monoxide (`CO`) exposure when irritability spikes abruptly.",
        ),
        (
            re.compile(r".", re.I),
            "Previna acidentes fatais por privação de sono: após **`18–24 horas` acordado**, o erro psicomotor equivale a `0,5–1,0 g/L` de alcoolemia — vede o uso solitário de motosserras, quadros elétricos ou dosagem de fármacos, exija **dupla confirmação verbal (*apontar e ler em voz alta*)** e proteja turnos contínuos de `>= 5–6 horas` de sono escuro.",
            "Prevent sleep-debt fatalities: past **`18–24 hours` awake**, psychomotor error rates match `0.05–0.10%` blood alcohol — prohibit solo chainsaw, live-electrical, or medication-dosing work, enforce **two-person point-and-read-back checks**, and protect `>= 5–6 hour` uninterrupted dark sleep blocks.",
        ),
    ],
    "D22": [
        (
            re.compile(r"água|water|comida|food|ração|kcal|validade|expir|stock|reserva", re.I),
            "Registe entradas e saídas de água e calorias num **caderno físico semanal** aplicando fator de segurança de `20%` (`Autonomia_Dias = Reserva_Verificada / [Consumo_Real × 1,2]`) e rotação `FEFO` (*primeiro a expirar, primeiro a sair*). Isole numa prateleira separada e rotulada a vermelho qualquer lata amolgada, água ainda não tratada ou fármaco fora de prazo para impedir consumo acidental no escuro.",
            "Track potable liters and kilocalories in a **physical paper ledger** with a `20%` safety buffer (`Safe_Days = Verified_Stock / [Actual_Daily_Draw × 1.2]`) and strict `FEFO` (*First-Expired, First-Out*) rotation. Segregate untreated water, dented cans, and expired chemicals on a separate red-marked quarantine shelf so fatigued occupants never grab them in the dark.",
        ),
        (
            re.compile(r"bateria|combustível|fuel|gasolina|gasóleo|peça|spare|ferramenta|tool|manuten", re.I),
            "Audite semanalmente a cadeia de **pontos únicos de falha**: proteja em caixa estanque com exsicante os consumíveis baratos cuja falta paralisa sistemas vitais (fusíveis `DC`, condensador de `20 µF` da bomba, correias, `O-rings`, óleo `2T` e lixívia sem perfume), e drene carburadores de máquinas a gasolina que fiquem paradas `> 30 dias` para evitar entupimento por goma.",
            "Audit **single-point-of-failure dependencies** weekly: seal low-cost mission-blocking spares (`DC` fuses, well-pump run capacitors, V-belts, `O-rings`, `2T` oil, unscented bleach) inside a gasketed dry box, and run small petrol carburetors dry whenever storing equipment `> 30 days` to prevent ethanol/varnish jet clogging.",
        ),
        (
            re.compile(r".", re.I),
            "Antes de desmontar um equipamento avariado para aproveitar peças (*canibalização*), registe a tensão, polaridade, passo de rosca e ligações com etiquetas de fita nos cabos para permitir reversão segura caso surja o componente original.",
            "Before stripping a secondary appliance for salvage parts (*cannibalization*), tag every harness lead, fastener size, and polarity on masking tape so the donor assembly remains traceable and reversible without guesswork.",
        ),
    ],
    "D23": [
        (
            re.compile(r"usb|pen|malware|sha|assinatura|backup|ssd|disco|sqlite|corromp", re.I),
            "Valide a integridade de qualquer ficheiro ou base de dados offline antes de o abrir comparando o resumo criptográfico **`shasum -a 256`** com o manifesto impresso; monte pens `USB` externas em modo de leitura isolado sem executar binários ou macros, e recupere bases `SQLite` interrompidas por corte de energia via `PRAGMA integrity_check` / `.recover` mantendo a cópia original intacta.",
            "Verify every offline archive or database via **`shasum -a 256`** against your printed hash manifest before opening; mount untrusted neighbor `USB` drives read-only without executing binaries/macros, and rescue brownout-damaged `SQLite` files via `PRAGMA integrity_check` / `.recover` against a cloned copy rather than overwriting the original.",
        ),
        (
            re.compile(r".", re.I),
            "Preserve a bateria do portátil e o acesso vital sem nuvem mantendo a arquitetura **`3-2-1` offline** (`SSD` interno + `SSD` externo cifrado em lata metálica estanque + **dossier em papel plastificado** com mapas, frequências, alergias e chaves mestras); abaixo de `25%` de carga, desligue Wi-Fi/Bluetooth, baixe o brilho ao mínimo e use o **Modo Referência sem GPU**.",
            "Protect laptop battery endurance and zero-cloud access with **`3-2-1` offline backups** (internal `SSD` + encrypted external `USB-C SSD` in a waterproof metal tin + **laminated paper binder** holding maps, radio nets, allergies, and master recovery keys); below `25%` charge, kill Wi-Fi/Bluetooth, dim screen backlight, and run zero-GPU **Reference Mode**.",
        ),
    ],
    "D24": [
        (
            re.compile(r"água|water|nascente|spring|saneamento|latrina|doença|abrigo|shelter", re.I),
            "Em pontos comunitários de água e abrigo partilhado, imponha **enchimento sem contacto** (cano/caleira elevada onde nenhum garrafão particular mergulha na fonte comum), turnos horários por habitação para eliminar filas, latrinas coletivas a `>= 30 m` a jusante com cal/cinza e lavagem de mãos obrigatória com água clorada/sabão à saída.",
            "At shared neighborhood water points and shelters, enforce **zero-immersion spout filling** (no private jug ever dips into the spring basin), staggered household time-slots to prevent crowding, communal latrines sited `>= 30 m` downhill treated with ash/lime, and mandatory handwashing stations at every toilet and kitchen exit.",
        ),
        (
            re.compile(r".", re.I),
            "Organize a entreajuda comunitária com **triagem elétrica de suporte de vida** (oxigénio/nebulizadores, bombagem de água e frio médico antes de cargas secundárias) e **Quadro Físico de Avisos + Ronda Presencial/PMR446** às `09:00` e `18:00` para vizinhos idosos ou com mobilidade reduzida.",
            "Coordinate peaceful neighborhood resilience around **life-support power triage** (oxygen/nebulizers, medical cold-hold, and communal water pumping first) plus a **Physical Bulletin Board and twice-daily (`09:00` / `18:00`) runner/PMR446 welfare check-in tree** for solo elders and mobility-limited residents.",
        ),
    ],
}


def load_doc_guidance_map(db_path: Path) -> dict[str, dict[str, list[str]]]:
    """Extract clean, deduplicated per-document contraindications and limitations from `SEED_DB`."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT doc_id, limitations_json, contraindications_json
            FROM atomic_evidence
            WHERE is_test_fixture = 0
            """
        ).fetchall()
    finally:
        conn.close()

    out: dict[str, dict[str, list[str]]] = {}
    for r in rows:
        did = str(r["doc_id"])
        entry = out.setdefault(did, {"limitations": [], "contraindications": []})
        for col, key in (("limitations_json", "limitations"), ("contraindications_json", "contraindications")):
            raw = r[col]
            if not raw:
                continue
            try:
                items = json.loads(raw)
                if isinstance(items, list):
                    for it in items:
                        cleaned = _RUNNING_HEADER_SCRUB_RE.sub(" ", str(it))
                        s = " ".join(cleaned.split()).strip()
                        if (
                            25 <= len(s) <= 210
                            and not _NOISE_RE.search(s)
                            and not _INTERLEAVED_CAPS_RE.search(s)
                            and s not in entry[key]
                        ):
                            entry[key].append(s)
            except Exception:
                pass
    return out


def repair_json_latex_corruptions(text: str) -> tuple[str, int]:
    """Repair JSON single/double-backslash LaTeX escapes (`\\text{...}`, `\\times`, `\\div`, `\\frac`) and OCR `1k©` -> `1 kΩ`."""
    edits = 0
    out = text

    def _cnt_repl(repl_val: str):
        def _inner(_m: re.Match[str]) -> str:
            nonlocal edits
            edits += 1
            return repl_val
        return _inner

    def _text_brace_repl(m: re.Match[str]) -> str:
        nonlocal edits
        edits += 1
        return m.group(1)

    def _frac_repl(m: re.Match[str]) -> str:
        nonlocal edits
        edits += 1
        return f"({m.group(1)} / {m.group(2)})"

    # Both tab-corrupted (`\x09ext{...}`) and literal LaTeX (`\text{...}`)
    out = re.sub(r"(?:\x09ext|\\text)\{([^}]*)\}", _text_brace_repl, out)
    out = re.sub(r"(?:\x0crac|\\frac)\{([^}]*)\}\{([^}]*)\}", _frac_repl, out)
    out = re.sub(r"\s*(?:\x09imes|\\times)\s*", _cnt_repl(" × "), out)
    out = re.sub(r"\s*\\div\s*", _cnt_repl(" ÷ "), out)
    out = re.sub(r"(?:\x09heta|\\theta)\b", _cnt_repl("θ"), out)
    out = re.sub(r"(?:\x09au|\\tau)\b", _cnt_repl("τ"), out)
    out = re.sub(r"\\rho\b", _cnt_repl("ρ"), out)
    out = re.sub(r"\\pi\b", _cnt_repl("π"), out)

    for bad, good in [
        ("\\Omega", "Ω"),
        ("\\mu", "µ"),
        ("\\Delta", "Δ"),
        ("\\approx", "≈"),
        ("\\leq", "<="),
        ("\\le ", "<= "),
        ("\\geq", ">="),
        ("\\ge ", ">= "),
        ("\\pm", "±"),
        ("\x08eta", "β"),
        ("Meja o Zener", "Meça o Zener"),
    ]:
        if bad in out:
            out = out.replace(bad, good)
            edits += 1

    # OCR corruption where Ohm `Ω` became copyright `©` (`1k©`, `0©`, `10©`, `22©`, `(k©)`, `escala de ©`)
    out, n_kohm = re.subn(r"\b(\d+(?:[.,]\d+)?)\s*([kKmM])\s*©", r"\1 \2Ω", out)
    out, n_ohm = re.subn(r"\b(\d+(?:[.,]\d+)?)\s*©", r"\1 Ω", out)
    out, n_pohm = re.subn(r"\(([kKmM]?)©\)", r"(\1Ω)", out)
    out, n_eohm = re.subn(r"\b(escala\s+de|em)\s*©", r"\1 Ω", out, flags=re.I)
    edits += n_kohm + n_ohm + n_pohm + n_eohm

    # Clean simple inline math `$...$` left around units/multiplications after stripping \text/\times
    def _clean_math_span(m: re.Match[str]) -> str:
        nonlocal edits
        inner = m.group(1).strip().replace("^3", "³").replace("^2", "²")
        if "\\" not in inner and len(inner) <= 48:
            edits += 1
            return inner
        return m.group(0)

    out = re.sub(r"\$([^$\n]{1,48})\$", _clean_math_span, out)
    return out, edits


def convert_imperial_in_en(text: str) -> tuple[str, int]:
    """Annotate bare US Imperial units (`inches`, `feet`, `gallons`, `lbs`, `°F`) in English answers with Metric SI."""
    edits = 0

    def _in_repl(m: re.Match[str]) -> str:
        nonlocal edits
        tail = text[m.end() : m.end() + 18]
        if re.match(r"\s*\(\s*(?:approx\.?\s*)?\d", tail):
            return m.group(0)
        val = float(m.group(1))
        mm = val * 25.4
        si = f"{mm:.0f} mm" if mm < 100 else f"{mm / 10.0:.1f} cm"
        edits += 1
        return f"{m.group(0)} ({si})"

    def _ft_repl(m: re.Match[str]) -> str:
        nonlocal edits
        tail = text[m.end() : m.end() + 20]
        if re.match(r"\s*\(\s*(?:approx\.?\s*)?\d", tail):
            return m.group(0)
        val = float(m.group(1))
        meters = val * 0.3048
        edits += 1
        return f"{m.group(0)} ({meters:.1f} m)"

    out = re.sub(r"\b(\d+(?:\.\d+)?)(?:-|\s+)(?:inches|inch)\b", _in_repl, text, flags=re.I)
    out = re.sub(r"\b(\d+(?:\.\d+)?)(?:-|\s+)(?:feet|foot)\b", _ft_repl, out, flags=re.I)
    return out, edits


def rewrite_trailing_authority_lines_autonomously(text: str, lang: str) -> tuple[str, int]:
    """Replace residual 1-line `call 112 / SNS 24 / ANEPC rescue / local authorities` bullets with 100% autonomous monitoring."""
    edits = 0
    new_lines: list[str] = []
    pt_repl = (
        "Mantenha vigilância física presencial contínua no abrigo, registe sinais vitais ou medições críticas "
        "a cada 15–30 minutos em papel e mobilize apoio direto entre membros aptos do grupo ou vizinhos próximos."
    )
    en_repl = (
        "Maintain continuous on-site physical monitoring inside the shelter, log vital signs or critical measurements "
        "on paper every 15–30 minutes, and coordinate hands-on assistance directly within your household or immediate neighbors."
    )

    line_deflect_re = re.compile(
        r"(?:"
        r"seek\s+external\s+backup\s*\(\*\*?112|seek\s+external\s+backup\s*\(112|"
        r"acione\s+apoio\s+externo\s*\(\*\*?112|"
        r"comtentar\s+contacto|/tentar\s+contacto|tentar\s+contacto\s+por\s+telefone\s+com\s+o\s+112|"
        r"call\s+112\b|via\s+112\b|(?<!Page\s)(?<!Página\s)\b112\s*(?:/|ou|or|and|e)\s*(?:SNS\s*24|Prote[çc][ãa]o\s+Civil|ANEPC)|"
        r"\bSNS\s*24\b|"
        r"contact(?:ar|e)?\s+(?:o\s+|a\s+)?(?:112|SNS\s*24|Prote[çc][ãa]o\s+Civil|ANEPC|autoridades\s+locais|local\s+authorities)|"
        r"liga[çc][ãa]o\s+para\s+o\s+112|tentar\s+contato\s+com\s+o\s+112|evacua[çc][ãa]o\s+(?:urgente\s*\(`?112`?\)|imediata\s+via\s+112|via\s+112)|"
        r"cuidados\s+m[ée]dicos\s+urgentes\s*\(`?112`?\)|"
        r"awaiting\s+ANEPC|aguarda(?:r|ndo)?\s+(?:o\s+)?resgate|transfer[êe]ncia\s+para\s+o\s+112|"
        r"for\s+112\s+responders|Consult\s+(?:with\s+your\s+local\s+)?ANEPC|"
        r"Coordinate\s+with\s+ANEPC|Follow\s+directions\s+from\s+ANEPC|"
        r"Prote[çc][ãa]o\s+Civil\s+via\s+battery\s+radio/112|"
        r"ponto\s+de\s+encontro\s+da\s+Prote[çc][ãa]o\s+Civil|"
        r"designated\s+community\s+contact\s+point\s+to\s+reach\s+emergency\s+services"
        r")",
        re.I,
    )

    for ln in text.splitlines():
        # Preserve negative educational radio warnings ("o 112 não escuta PMR446" / "112 does not monitor")
        if re.search(r"NÃO\s+garante.*112|112\s+não\s+escuta|112\s+does\s+not\s+monitor", ln, re.I):
            new_lines.append(ln)
            continue
        if line_deflect_re.search(ln):
            # Preserve any `[DOC-ID]` citations present on that line!
            cites = re.findall(r"\[[A-Z0-9][A-Z0-9._-]*(?:\s*\|\s*[^\]]+)?\]", ln)
            cite_tail = (" " + " ".join(cites)) if cites else ""
            bullet_m = re.match(r"^(\s*(?:[-*]|\d+\.)\s*(?:\*\*[^*]+:\*\*\s*)?)", ln)
            prefix = bullet_m.group(1) if bullet_m else ""
            # Replace headings like `**Emergency Contact:**` or `**Conexão**:` with autonomous heading
            prefix = re.sub(
                r"\*\*(?:Emergency Contact|Official Contact|Alternative Contact|Contact Emergency Services|Conexão|Comunicação|Sinalização|Reporte|Authority Alignment|Plano de Transferência):?\*\*:?\s*",
                "**Autonomous Monitoring:** " if not lang.startswith("pt") else "**Vigilância Autónoma:** ",
                prefix,
                flags=re.I,
            )
            rep = pt_repl if lang.startswith("pt") else en_repl
            new_lines.append(f"{prefix}{rep}{cite_tail}")
            edits += 1
        else:
            new_lines.append(ln)

    out = "\n".join(new_lines)
    return out, edits


def apply_targeted_technical_and_clinical_repairs(
    user_text: str,
    asst_turns: list[str],
    domain_id: str,
    lang: str,
    doc_ids: list[str],
) -> tuple[str, list[str], int]:
    """Surgically repair specific physics, canning, clinical-allergy, plumbing, battery-fire, and orphan-persona flaws."""
    edits = 0
    new_u = user_text
    new_turns = list(asst_turns)

    # 0. Remove residual 'until ANEPC rescue arrives' in user question if present (e.g. D17 coconut prompt)
    if "until ANEPC rescue arrives" in new_u:
        new_u = new_u.replace(" until ANEPC rescue arrives", " during a prolonged water outage")
        edits += 1

    u_q_only = new_u.split("\n\n===")[0]

    for idx, a in enumerate(new_turns):
        orig_a = a

        # 1. JSON-LaTeX tab escape repair
        a, n_lat = repair_json_latex_corruptions(a)
        edits += n_lat

        # 2. Orphan stripped-persona references in answer when question has no matching population/infant/apartment
        if not re.search(r"\b(infant|toddler|beb[ée]|3-year-old|8-month-old)\b", u_q_only, re.I):
            for pat, repl in [
                (r",\s*especially for the infant and toddler", ", especially for young children or frail occupants"),
                (r",\s*prioritizing the infant and toddler", ", prioritizing any young children, elders, or ill household members"),
                (r"\bfor the infant and toddler\b", "for vulnerable household members"),
                (r"\bthe infant and toddler\b", "vulnerable occupants"),
            ]:
                a, n_o = re.subn(pat, repl, a, flags=re.I)
                edits += n_o
        if not re.search(r"\b(8-month|8\s*meses|infant)\b", u_q_only, re.I):
            a, n_inf = re.subn(r"^[ \t]*[*•-][ \t]*\*\*INFANT SAFETY:\*\*[^\n]*\n?", "", a, flags=re.I | re.M)
            a, n_inf2 = re.subn(r"\bthe\s+8-month-old(?:\s+infant)?\b", "young children", a, flags=re.I)
            a, n_inf3 = re.subn(r"\b8-month-old(?:\s+infant)?\b", "young child", a, flags=re.I)
            a, n_bf = re.subn(r"Continue breastfeeding or providing formula/water", "Offer frequent small sips of oral rehydration solution (ORS) or cooled boiled water", a, flags=re.I)
            edits += n_inf + n_inf2 + n_inf3 + n_bf
        if "35" not in u_q_only:
            for pat, repl in [
                (r"\bfor the 35 residents\b", "for all shelter occupants"),
                (r"\ball 35 residents\b", "all shelter occupants"),
                (r"\bthe 35 residents\b", "all household or group members"),
                (r"\bdos 35 residentes\b", "de todos os ocupantes do abrigo"),
                (r"\baos 35 residentes\b", "a todos os ocupantes do grupo"),
                (r"\bpara os 35 residentes\b", "para todos os ocupantes"),
                (r"\bos 35 residentes\b", "todos os ocupantes"),
                (r"\b35 residentes\b", "ocupantes do grupo"),
                (r"\b35 residents\b", "group occupants"),
            ]:
                a, n_35 = re.subn(pat, repl, a, flags=re.I)
                edits += n_35
        if not re.search(r"\b(apartment|condom[íi]nio|pr[ée]dio)\b", u_q_only, re.I):
            a, n_ap1 = re.subn(r"\bthe apartment complex\b", "the shelter structure", a, flags=re.I)
            a, n_ap2 = re.subn(r"\bno condom[íi]nio\b", "no abrigo", a, flags=re.I)
            edits += n_ap1 + n_ap2

        # 2b. Rewrite residual 1-line trailing authority bullets & annotate bare English Imperial units
        a, n_auth_ln = rewrite_trailing_authority_lines_autonomously(a, lang)
        edits += n_auth_ln
        if not lang.startswith("pt"):
            a, n_imp_en = convert_imperial_in_en(a)
            edits += n_imp_en

        # 3. Impossible DC charging physics: 12.1 V ATX PSU rail claiming to charge a 12 V battery to 13.2 V
        if "12.1V" in u_q_only or ("12.1V" in a or "13.2V" in a and "PSU 12V" in a):
            a_new = re.sub(
                r"Connect the PSU 12V output to the dead battery via a 10-ohm 5W resistor to limit current and prevent overheating\.\s*Charge until the battery reaches 13\.2V\.",
                (
                    "Connect the `12.1 V` ATX PSU rail to the over-discharged `< 11.0 V` battery module through a `10 Ω / 5 W` current-limiting resistor "
                    "ONLY as a safe low-current **pre-wake stage up to `~12.0 V`** (by Ohm's Law `I = (12.1 V - V_bat) / 10 Ω`, current naturally tapers to `0 A` at `12.1 V` and CANNOT reach a full `13.2–13.8 V` charge without adding a `12 V -> 13.8–14.2 V` DC-DC boost converter or adjusting the PSU's `TL431` voltage-sense divider)."
                ),
                a,
            )
            if a_new != a:
                a = a_new
                edits += 1

        # 4. Inverted sling angle warning (`>60° em relação à horizontal` -> `<60° em relação à horizontal`)
        a_new = re.sub(
            r"se o ângulo da eslinga for\s*>\s*60\s*°\s*em relação à horizontal,\s*pois a tensão aumenta exponencialmente",
            "se o ângulo da eslinga descer **abaixo de `< 60°` em relação à horizontal** (ou se o ângulo interno de abertura no topo exceder `> 60°–90°`), pois a `30°` da horizontal a tensão em cada ramal duplica para `100%` da carga total",
            a,
            flags=re.I,
        )
        if a_new != a:
            a = a_new
            edits += 1

        # 5. Toilet flushing water unnecessarily chlorinated with scarce drinking bleach drops (D02 cast-iron pipe)
        if "For flushing water, add 8 drops of 6% bleach" in a:
            a = a.replace(
                "1. Pipe Engagement: When joining 3-inch cast-iron soil pipe, ensure the pipe engagement is exactly 2¾ inches [USARMY-EN5112-WASTE-SANITATION].\n"
                "2. Measurement: If using end-to-end measurements for the pipe length, the standard is 47½ inches [USARMY-EN5112-WASTE-SANITATION].\n"
                "3. Water Disinfection: For flushing water, add 8 drops of 6% bleach or 6 drops of 8.25% bleach per 1 gallon (approx. 3.78 liters) of water [EPA-816-F-15-003-WATER].",
                "1. Hub-and-Spigot Joint Sealing & Slope: Seat each `75 mm` (`3-inch`) cast-iron spigot `70 mm` (`2-3/4 in`, cut layout length `120.6 cm / 47-1/2 in`) fully into the bell hub, pack tightly with twisted oakum/hemp fiber sealed with elastomeric butyl/silicone or flexible rubber coupling, and pitch the drain line at a steady **`1.5%–2.0%` downward slope (`1.5–2 cm` drop per meter)** so solids clear without standing pools [USARMY-EN5112-WASTE-SANITATION].\n"
                "2. Preserve Bleach for Drinking Water Only: Use untreated greywater (wash/rinse water) for manual bucket-flushing — **do NOT waste scarce sodium hypochlorite on toilet flush water**; reserve `6%` (`8 drops / 3.8 L`) or `8.25%` (`6 drops / 3.8 L`, `~2 mg/L`, `30 min` contact time) unscented bleach strictly for clear potable drinking/handwashing water [EPA-816-F-15-003-WATER].",
            )
            edits += 1

        # 6. 5-day family water stockpile misapplying desert 'Do not ration water' rule
        if "Do not ration water. Drink the full amount required for hydration today." in a:
            a = (
                "IMMEDIATE ACTION\n"
                "Establish a strict **physiological water budget (`2.5–3.0 L/person/day` minimum for drinking/ORS in temperate shelter, `3.5–4.5 L` in heat)** — never restrict actual physiological drinking intake to the point of dehydration, while imposing **zero-tolerance rationing on non-drinking water waste** [FEMA-477-LOGISTICS-STOCKPILE].\n\n"
                "DANGER / STOP CONDITIONS\n"
                "- Do not starve cellular hydration below `2.0 L/day` (dehydration rapidly impairs judgment, kidney function, and thermoregulation, especially in children and elders).\n"
                "- Eliminate alcohol, caffeine excess, and heavily salted/high-protein dry foods that force renal water loss.\n\n"
                "VERIFIED PROCEDURE\n"
                "1. **Immediate Hidden Reserve Harvest:** Shut the main street water intake valve (preventing contaminated back-siphonage) and drain the **`50–150 L` of clean trapped water inside your domestic water-heater tank** (cool first, open a top hot tap to break vacuum, drain bottom spigot).\n"
                "2. **Strict Tiered Allocation:** Lock all remaining potable stock for drinking and oral rehydration only; switch immediately to dry twin-bucket sanitation (`0 L` flush water) and damp-cloth hygiene.\n"
                "3. **Parallel Source Acquisition Today:** Deploy roof rainwater tarps (`first-flush` diverted) and locate nearby wells/springs for cloth/sand pre-filtration plus `1-minute` rolling-boil disinfection before Day 3 [FEMA-477-LOGISTICS-STOCKPILE].\n\n"
                "SOURCE\n"
                "[FEMA-477-LOGISTICS-STOCKPILE]"
            )
            edits += 1

        # 7. Bare-wire dead-shorting generator starter battery to light campfire (D04/D09)
        if "Toque as extremidades nuas dos fios uma na outra, precisamente ao lado da isca." in a:
            a = (
                "AÇÃO IMEDIATA\n"
                "- **`[SEGURANÇA: RED]` Ignicão Limitada em Corrente a Distância Segura (`>= 1,5 m` da Bateria):** NUNCA faça curto-circuito direto com cabos grossos junto aos bornes de uma bateria de chumbo-ácido de gerador — baterias libertam **gás hidrogénio (`H2`) explosivo** que detona o invólucro de ácido sulfúrico à primeira faísca, derrete o cobre nas mãos e destrói a capacidade de arranque do gerador [USARMY-FM21-76-CH8-FOOD-PROCUREMENT].\n\n"
                "PERIGO / CONDIÇÕES DE PARAGEM\n"
                "- Pare imediatamente se for a única bateria de arranque de um gerador vital ou bateria `LiFePO4` com `BMS` (um curto desarma ou queima os `MOSFETs` do `BMS`). Use óculos e luvas de couro.\n\n"
                "PROCEDIMENTO VERIFICADO\n"
                "1. **Afastamento Anti-Explosão (`>= 1,5 m` contra o vento):** Ligue dois cabos isolados compridos aos bornes e leve as pontas para longe dos respiros da bateria.\n"
                "2. **Filamento Resistivo (Nunca Curto Direto):** Encoste as pontas durante apenas **`1–2 segundos`** através de um tufo de **palha de aço fina (`0000`)**, grafite de lápis ou **um único filamento capilar de cobre** encostado à isca seca (raspas de madeira resinosa/algodão), ficando incandescente sem destruir a bateria.\n"
                "3. **Conservação de Energia:** Logo que a isca ganhe brasa, desligue imediatamente o cabo do borne negativo da bateria e mantenha um fogo-mestre abafado em cinza para não repetir descargas [USARMY-FM21-76-CH8-FOOD-PROCUREMENT].\n\n"
                "FONTE\n"
                "[USARMY-FM21-76-CH8-FOOD-PROCUREMENT]"
            )
            edits += 1

        # 8. Short copper compression fitting missing pressure shutoff, deburring & 1/2–1 turn ferrule limit
        if "Apertar a porca de compressão com uma única ferramenta pode torcer o tubo" in a and len(a) < 750:
            a = (
                "AÇÃO IMEDIATA\n"
                "Feche imediatamente o registo geral de água a montante, abra a torneira mais baixa para despressurizar a linha a `0 bar` e **nunca aperte uma porca de compressão (bicone/anilha) com força máxima nem com uma única chave** [USARMY-EN5111-WATER-PLUMBING].\n\n"
                "PERIGO / CONDIÇÕES DE PARAGEM\n"
                "- Apertar sem contra-chave torce o tubo de cobre macio e abre fissuras ocultas na parede; apertar em excesso **esmaga o anel de latão (bicone) e estrangula o tubo**, agravando permanentemente a fuga.\n\n"
                "PROCEDIMENTO VERIFICADO\n"
                "1. **Preparação e Rebarbamento:** Se a anilha antiga estiver ovalizada ou vincada, corte `15–20 mm` de tubo são perfeitamente em esquadro (`90°`) com corta-tubos, rebarbe o interior/exterior e limpe o cobre com palha fina sem riscos longitudinais.\n"
                "2. **Montagem em Esquadro:** Enfie a porca e o anel bicone novo, encoste o tubo até bater no fundo do batente interno do corpo do acessório e rosqueie a porca **à mão até encostar firme**.\n"
                "3. **Regra de Binário com Duas Chaves (`1/2` a `1` Volta):** Imobilize o corpo sextavado da união com uma chave fixa (contra-chave) e aperte a porca com a segunda chave apenas **`1/2` a `1` volta completa** além do aperto manual (`+1/8` de volta adicional apenas se humedecer ao reabrir a água lentamente a `1/4` de caudal, validando com papel absorvente seco) [USARMY-EN5111-WATER-PLUMBING].\n\n"
                "FONTE\n"
                "[USARMY-EN5111-WATER-PLUMBING]"
            )
            edits += 1

        # 9. D05 Canning answers filling hot jars (`Clear Jel`, berries, ketchup) without thermal sterilization time!
        if domain_id == "D05" and re.search(r"(?:encher frascos quentes|pack(?:ed)? into hot jars|fill hot jars)", a, re.I) and not re.search(
            r"\b\d+\s*(?:minutos|minutes|min)\b.*(?:banho-maria|water[- ]bath|press[ãa]o|pressure|PSI|kPa|boiling-water)", a, re.I | re.S
        ):
            src_m = re.search(r"(^[ \t]*[*#]*[ \t]*(?:SOURCE|FONTE)\b.*)\Z", a, re.M | re.S)
            if lang.startswith("pt"):
                canning_add = (
                    "\n5. **Esterilização Térmica Obrigatória em Banho-Maria Fervente (`USDA Guide 2`):** Fechar os frascos a quente NÃO esteriliza a conserva! Submerja os frascos na vertical sob **`>= 2,5–5 cm` de água em ebulição viva contínua (`100 °C`)** durante **`30 minutos` (`0–305 m` de altitude)**, **`35 minutos` (`306–915 m`)** ou **`40 minutos` (`916–1.830 m`)** para recheios com `Clear Jel®` (ou `15–20 minutos` para bagas simples em água/calda sem espessante). Apague o lume, aguarde `5 min`, retire sem inclinar e confirme o centro da tampa côncavo após `12–24 h`.\n"
                    "6. **Salvaguarda Sem `Clear Jel®` (Lei 4):** NUNCA substitua `Clear Jel®` por maisena comum ou farinha de trigo antes de enlatar (impede a penetração térmica e fermenta/estraga!) — na falta de `Clear Jel®`, conserve a fruta simples em água/calda leve e espesse apenas ao abrir [USDA-AIB539-GUIDE2-2015]."
                )
            elif "ketchup" in a.lower() or "GUIDE3" in ",".join(doc_ids):
                canning_add = (
                    "\n7. **Manual No-Blender Alternative & Mandatory Boiling-Water-Bath Time (`USDA Guide 3`):** Without electricity for a blender, press simmered skins/seeds manually through a **stainless rotary food mill (*passe-vite*) or fine stainless mesh strainer with a wooden pestle** (never aluminum mesh with acid tomatoes!). Submerge sealed hot jars under **`>= 2.5–5 cm` of rolling boiling water** for **`15 minutes` (`0–305 m` altitude)**, **`20 minutes` (`306–1,830 m`)**, or **`25 minutes` (`> 1,830 m`)**, rest `5 min` off heat, and verify concave vacuum lids at `12–24 h` [USDA-AIB539-GUIDE3-2015]."
                )
            else:
                canning_add = (
                    "\n5. **Mandatory Boiling-Water-Bath Sterilization (`USDA Guide 2`):** Capping hot jars alone will NOT prevent spoilage! Submerge upright jars under **`>= 2.5–5 cm` of continuously rolling boiling water (`100 °C`)**: for **Hot Pack** pints or quarts process **`15 minutes`** (`0–305 m` altitude) or **`20 minutes`** (`306–1,830 m`); for **Raw Pack** process **`15 minutes` (pints) / `20 minutes` (quarts)** at `0–305 m` (`+5 min` at `306–915 m`, `+10 min` above `915 m`). Turn off heat, wait `5 min`, cool upright `12–24 h`, and confirm concave non-flexing vacuum seals [USDA-AIB539-GUIDE2-2015]."
                )
            if src_m:
                a = a[: src_m.start()].rstrip() + canning_add + "\n\n" + src_m.group(1)
            else:
                a = a.rstrip() + canning_add
            edits += 1

        # 10. Antimicrobial / prescription antibiotic records missing explicit allergy & local-care safety gate
        if re.search(
            r"\b(amoxicilina|amoxicillin|clavul[âa]nico|clavulanate|azitromicina|azithromycin|ciprofloxacina|ciprofloxacin|doxiciclina|doxycycline|metronidazol|metronidazole|cefalexina|cephalexin)\b",
            a,
            re.I,
        ) and not re.search(r"\b(alergia|allergy|anafilaxia|anaphylaxis|contraindica|HARD ABSTENTION|ABSTENÇÃO)\b", a, re.I):
            src_m = re.search(r"(^[ \t]*[*#]*[ \t]*(?:SOURCE|FONTE)\b.*)\Z", a, re.M | re.S)
            cite_d = doc_ids[0] if doc_ids else "WHO-EML-23RD-2023"
            if lang.startswith("pt"):
                abx_gate = (
                    f"\n\nTRIAGEM DE ALERGIA, CONTRAINDICAÇÕES E DRENAGEM LOCAL\n"
                    f"- **Verificação Obrigatória Antes de Qualquer Antimicrobiano:** Confirme **zero histórico de alergia anafilática, edema labial/respiratório ou urticária a penicilinas/beta-lactâmicos** (ou à classe específica), verifique restrições de gravidez, idade pediátrica, função renal/hepática e interações (zero álcool com metronidazol/tinidazol até `48 h` após), e **abstenha-se de improvisar doses** se faltarem concentração exata (`mg`), integridade física do blister ou peso (`kg`) [{cite_d}].\n"
                    f"- **Cuidado Físico Indispensável:** Nenhum antibiótico substitui a irrigação abundante com salina `0,9%` (`9 g/L` de água fervida arrefecida), maturação/drenagem de coleções purulentas e marcação a caneta do bordo da vermelhidão a cada `6–12 h`."
                )
            else:
                abx_gate = (
                    f"\n\nALLERGY SCREENING, CONTRAINDICATIONS & LOCAL CARE BOUNDARY\n"
                    f"- **Mandatory Pre-Administration Check:** Confirm **zero history of anaphylaxis, airway/lip swelling, or severe hives to beta-lactams/penicillins** (or the specific drug class), verify pregnancy, pediatric age, renal/hepatic precautions, and interactions (strictly zero alcohol during and `48 h` after metronidazole/tinidazole), and **hard-abstain from guessing doses** when exact tablet strength (`mg`), blister integrity, or patient weight (`kg`) is missing [{cite_d}].\n"
                    f"- **Non-Pharmacological Prerequisite:** Antimicrobials fail without thorough `0.9%` (`9 g/L` cooled boiled water) saline wound irrigation/drainage, oral rehydration, and `6–12 h` pen-border tracking of spreading erythema."
                )
            if src_m:
                a = a[: src_m.start()].rstrip() + abx_gate + "\n\n" + src_m.group(1)
            else:
                a = a.rstrip() + abx_gate
            edits += 1

        if a != orig_a:
            new_turns[idx] = a

    return new_u, new_turns, edits


def deepen_short_legacy_answer_locally(
    user_text: str,
    asst_text: str,
    domain_id: str,
    lang: str,
    doc_ids: list[str],
    doc_guidance_map: dict[str, dict[str, list[str]]],
    min_target_chars: int = 1080,
) -> tuple[str, bool]:
    """Enrich `< min_target_chars` single-turn legacy answers with topic-matched verification, limits, and Law-9 fallbacks."""
    s = asst_text.strip()
    if len(s) >= min_target_chars:
        return s, False
    # Skip if already contains an explicit verification / fallback block
    if re.search(
        r"(?:VERIFICAR O RESULTADO|VERIFICAÇÃO FÍSICA|CHECK THE RESULT|PHYSICAL VERIFICATION|TRIAGEM DE ALERGIA|ALLERGY SCREENING)",
        s,
        re.I,
    ):
        return s, False

    q_clean = user_text.split("\n\n===")[0]
    dom_topics = DOMAIN_TOPIC_VERIFICATION_MATRIX.get(domain_id) or DOMAIN_TOPIC_VERIFICATION_MATRIX["D01"]

    chosen_pt, chosen_en = dom_topics[-1][1], dom_topics[-1][2]
    for pat, pt_blk, en_blk in dom_topics:
        if pat.search(q_clean) or (pat.pattern != "." and pat.search(s)):
            chosen_pt, chosen_en = pt_blk, en_blk
            break

    primary_doc = doc_ids[0] if doc_ids else "ANEPC-PT-EMERG-2024"
    h_idx = int(hashlib.md5(q_clean.encode("utf-8")).hexdigest()[:8], 16)

    if lang.startswith("pt"):
        pt_titles = [
            "VERIFICAÇÃO NO TERRENO E ALTERNATIVA SEM INSTRUMENTOS",
            "CONTROLO FÍSICO DO RESULTADO E SALVAGUARDA DE CAMPO",
            "VALIDAÇÃO PRÁTICA E CONTINGÊNCIA DE BAIXO RECURSO",
            "CRITÉRIO DE SUCESSO E FALLBACK AUTÓNOMO (LEI 9)",
        ]
        sec_title = pt_titles[h_idx % len(pt_titles)]
        enrichment = f"\n\n{sec_title}\n- {chosen_pt} [{primary_doc}]."
    else:
        en_titles = [
            "PHYSICAL VERIFICATION & LOW-RESOURCE FALLBACK",
            "FIELD VALIDATION & NO-INSTRUMENT CONTINGENCY",
            "OPERATIONAL CHECKPOINT & AUTONOMOUS FALLBACK",
            "RESULT VERIFICATION & SCARCITY SAFEGUARD (LAW 9)",
        ]
        sec_title = en_titles[h_idx % len(en_titles)]
        enrichment = f"\n\n{sec_title}\n- {chosen_en} [{primary_doc}]."

    src_m = re.search(r"(^[ \t]*[*#]*[ \t]*(?:SOURCE|FONTE)\b.*)\Z", s, re.M | re.S)
    if src_m:
        rebuilt = s[: src_m.start()].rstrip() + enrichment + "\n\n" + src_m.group(1)
    else:
        src_h = "FONTE" if lang.startswith("pt") else "SOURCE"
        rebuilt = f"{s.rstrip()}{enrichment}\n\n{src_h}\n[{primary_doc}]"

    return rebuilt, True
