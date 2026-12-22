# CALC CHAT's GCSE dictionary index (calculator and PC): put it next to chat.py with bio.py, bio2.py, chem.py, chem2.py,
# phys.py, phys2.py, maths.py, geo.py and stats.py. brain.py asks find() first; only the one file holding the answer is loaded, then freed.
# K: every key word in each file, between slashes. If you add an entry to a file, add its keys to that file's line here too.
F = ("bio", "bio2", "chem", "chem2", "phys", "phys2", "maths", "geo", "stats")
K = (     '/eukaryotic cell/eukaryote/eukaryotes/prokaryotic cell/prokaryote/prokaryotes/animal cell/plant cell/nucleus/cytoplasm/cell membrane/mitochondria/mitochondrion/ribosome/ribosomes/chloroplast'
     '/chloroplasts/cell wall/vacuole/permanent vacuole/plasmid/plasmids/chlorophyll/specialised cell/specialized cell/cell specialisation/differentiation/sperm cell/root hair cell/nerve cell/neurone/neuron'
     '/xylem/phloem/microscope/light microscope/electron microscope/magnification/resolution/micrometre/micrometer/um/chromosome/chromosomes/cell cycle/stem cell/stem cells/embryonic stem cell'
     '/adult stem cell/bone marrow/meristem/therapeutic cloning/binary fission/diffusion/active transport/concentration gradient/partially permeable/partially permeable membrane/semi permeable'
     '/surface area to volume ratio/surface area volume ratio/sa v ratio/exchange surface/exchange surfaces/alveoli/alveolus/villi/villus/turgid/plasmolysis/plasmolysed/flaccid/tissue/organ/organ system'
     '/enzyme/enzymes/active site/lock and key/lock and key model/denatured/denature/denaturing/optimum temperature/digestion/digestive system/amylase/carbohydrase/protease/lipase/bile/emulsify'
     '/emulsification/food test/food tests/iodine test/test for starch/benedicts test/benedicts/test for sugar/biuret test/test for protein/circulatory system/double circulatory system/double circulation'
     '/atrium/atria/ventricle/ventricles/aorta/vena cava/pulmonary artery/pulmonary vein/coronary artery/coronary arteries/pacemaker/artery/arteries/vein/veins/capillary/capillaries/red blood cell'
     '/red blood cells/erythrocyte/haemoglobin/hemoglobin/white blood cell/white blood cells/plasma/platelet/platelets/coronary heart disease/chd/stent/stents/statin/statins/ventilation/breathing/trachea'
     '/bronchi/bronchus/bronchioles/cardiac output/communicable disease/non communicable disease/risk factor/risk factors/cancer/tumour/tumor/benign/malignant/pathogen/pathogens/measles/hiv/aids/salmonella'
     '/gonorrhoea/gonorrhea/malaria/tobacco mosaic virus/tmv/rose black spot/black spot/vector/phagocytosis/phagocyte/antibody/antibodies/antigen/antigens/antitoxin/antitoxins/vaccination/vaccine/vaccines'
     '/immunisation/herd immunity/antibiotic resistance/resistant bacteria/mrsa/painkiller/painkillers/drug testing/clinical trial/clinical trials/placebo/double blind trial/double blind/monoclonal antibody'
     '/monoclonal antibodies/aspirin/digitalis/plant defence/plant defences/nitrate deficiency/magnesium deficiency/chlorosis/transpiration/stomata/stoma/guard cells/translocation/potometer/leaf structure/',
     '/photosynthesis equation/limiting factor/limiting factors/inverse square law/glucose uses/uses of glucose/aerobic respiration/anaerobic respiration/fermentation/lactic acid/oxygen debt/metabolism'
     '/homeostasis/negative feedback/nervous system/central nervous system/cns/stimulus/stimuli/receptor/receptors/effector/effectors/sensory neurone/sensory neuron/motor neurone/motor neuron/relay neurone'
     '/relay neuron/synapse/synapses/reflex/reflex arc/reflex action/reaction time/cerebral cortex/cerebellum/medulla/eye/retina/accommodation/myopia/short sighted/hyperopia/long sighted/thermoregulation'
     '/body temperature/vasodilation/vasoconstriction/endocrine system/hormone/hormones/pituitary gland/pituitary/adrenaline/thyroxine/insulin/glucagon/glycogen/blood glucose/blood sugar/diabetes'
     '/type 1 diabetes/type 2 diabetes/kidney/kidneys/urea/adh/dialysis/puberty/menstrual cycle/menstruation/fsh/lh/oestrogen/estrogen/progesterone/testosterone/ovulation/contraception/contraceptive/ivf'
     '/auxin/auxins/phototropism/gravitropism/geotropism/gibberellin/gibberellins/ethene/meiosis/gamete/gametes/sexual reproduction/asexual reproduction/genome/allele/alleles/dominant/recessive/homozygous'
     '/heterozygous/genotype/phenotype/punnett square/monohybrid cross/genetic cross/sex determination/xx xy/cystic fibrosis/polydactyly/carrier/embryo screening/mutation/mutations/variation'
     '/protein synthesis/nucleotide/nucleotides/double helix/natural selection/selective breeding/artificial selection/genetic engineering/genetic modification/gm/cloning/speciation/species/extinction'
     '/fossil record/fossils/classification/linnaeus/three domain system/three domains/domains/binomial system/binomial name/ecosystem/community/population/habitat/biotic factor/biotic/abiotic factor'
     '/abiotic/interdependence/stable community/adaptation/adaptations/extremophile/extremophiles/producer/producers/consumer/consumers/predator prey/predator prey cycle/quadrat/quadrats/transect'
     '/carbon cycle/water cycle/decomposer/decomposers/decay/biodiversity/eutrophication/deforestation/peat bog/peat bogs/trophic level/trophic levels/pyramid of biomass/biomass transfer'
     '/efficiency of biomass transfer/food security/',
     '/atomic number/proton number/mass number/isotope/isotopes/relative atomic mass/ar/ion/ions/cation/cations/anion/anions/electron shell/electron shells/energy level/energy levels/electronic structure'
     '/electron configuration/electronic configuration/compound/compounds/mixture/mixtures/plum pudding model/nuclear model/rutherford/alpha scattering/group/groups/period/periods/mendeleev/metal/metals'
     '/non metal/non metals/alkali metals/group 1/halogens/group 7/noble gases/group 0/group 8/transition metals/transition metal/ionic bonding/ionic bond/covalent bonding/covalent bond/metallic bonding'
     '/metallic bond/ionic compound/ionic compounds/giant ionic lattice/lattice/simple molecule/simple molecular/small molecules/intermolecular forces/intermolecular force/giant covalent'
     '/giant covalent structure/macromolecule/diamond/graphite/graphene/fullerene/fullerenes/buckminsterfullerene/nanotube/nanotubes/carbon nanotube/nanoparticle/nanoparticles/nanoscience/alloy/alloys'
     '/states of matter/state symbols/conservation of mass/relative formula mass/mr/percentage by mass/mole/moles/mol/avogadro/avogadro constant/avogadros number/moles equation/number of moles'
     '/limiting reactant/limiting reagent/concentration/concentration of solution/molar volume/volume of gas/percentage yield/yield/atom economy/titration/empirical formula/balanced equation'
     '/balancing equations/half equation/half equations/ionic equation/oxidation/reduction/redox/oil rig/reactivity series/displacement reaction/extraction of metals/extracting metals/ore/ores/phytomining'
     '/bioleaching/alkali/alkalis/base/bases/neutralisation/neutralization/salt/salts/acid and metal/metal and acid/acid and carbonate/carbonate and acid/strong acid/strong acids/weak acid/weak acids'
     '/indicator/indicators/making salts/soluble salt/electrolysis/electrolyte/cathode/anode/electrolysis of brine/brine/electrolysis of aluminium/exothermic/endothermic/activation energy/reaction profile'
     '/energy level diagram/bond energy/bond energies/chemical cell/battery/fuel cell/hydrogen fuel cell/rate of reaction/rate/collision theory/factors affecting rate/catalyst/catalysts/reversible reaction'
     '/reversible reactions/equilibrium/dynamic equilibrium/le chatelier/le chateliers principle/haber process/ammonia/npk fertiliser/fertiliser/fertilizer/',
     '/crude oil/hydrocarbon/hydrocarbons/alkane/alkanes/alkene/alkenes/saturated/unsaturated/bromine water/test for alkenes/test for alkene/fractional distillation/fraction/fractions/viscosity/flammability'
     '/combustion/complete combustion/incomplete combustion/cracking/homologous series/functional group/alcohol/alcohols/carboxylic acid/carboxylic acids/ester/esters/polymer/polymers/monomer/monomers'
     '/addition polymerisation/addition polymer/condensation polymerisation/condensation polymer/amino acid/amino acids/dna structure/pure substance/pure/formulation/formulations/chromatography'
     '/paper chromatography/rf value/rf/filtration/crystallisation/distillation/simple distillation/test for hydrogen/test for oxygen/test for carbon dioxide/test for chlorine/flame test/flame tests'
     '/metal hydroxide/hydroxide precipitate/precipitate test/test for carbonate/test for carbonates/test for halide/test for halides/silver nitrate/test for sulfate/test for sulfates/instrumental methods'
     '/flame emission spectroscopy/atmosphere/earths atmosphere/early atmosphere/oxygen in atmosphere/how oxygen formed/carbon dioxide decrease/greenhouse gas/greenhouse gases/global warming'
     '/carbon footprint/carbon monoxide/sulfur dioxide/nitrogen oxides/nox/particulates/soot/acid rain/finite resource/finite resources/renewable resource/renewable resources/sustainable development'
     '/potable water/drinking water/water treatment/desalination/waste water/sewage treatment/life cycle assessment/lca/recycling metals/reuse/corrosion/rusting/rust/sacrificial protection/galvanising'
     '/ceramics/glass/composite/composites/thermosetting polymer/thermosoftening polymer/ldpe hdpe/polyethene/polythene/',
     '/energy store/energy stores/energy transfer/energy transfers/conservation of energy/kinetic energy/ke/gravitational potential energy/gpe/elastic potential energy/work done/work/power/efficiency'
     '/dissipated/wasted energy/specific heat capacity/shc/specific latent heat/latent heat/thermal conductivity/insulation/conduction/convection/radiation heat/infrared radiation/energy resources'
     '/energy resource/renewable energy/non renewable energy/fossil fuels/charge/electric charge/current/electric current/potential difference/pd/voltage/resistance/ohms law/ohmic conductor/filament lamp'
     '/diode/thermistor/ldr/light dependent resistor/series circuit/series/parallel circuit/parallel/electrical power/energy transferred electrical/direct current/dc/alternating current/ac/mains electricity'
     '/mains/live wire/neutral wire/earth wire/fuse/national grid/step up transformer/step down transformer/static electricity/static/electric field/particle model/density equation/internal energy'
     '/change of state/gas pressure/boyles law/pressure and volume/pressure/atom size/radioactive decay/activity/count rate/alpha/alpha particle/alpha radiation/beta/beta particle/beta radiation/gamma'
     '/gamma ray/gamma radiation/ionising radiation/ionising/half life/halflife/irradiation/contamination/radioactive contamination/background radiation/nuclear fission/fission/nuclear fusion/fusion'
     '/chain reaction/nuclear equation/',
     '/scalar/scalars/vector quantity/vector quantities/contact force/contact forces/non contact force/non contact forces/weight/mass/gravitational field strength/g/resultant force/centre of mass'
     '/free body diagram/hookes law/spring constant/limit of proportionality/elastic deformation/inelastic deformation/plastic deformation/moment/moments/lever/levers/gear/gears/distance/displacement'
     '/speed equation/average speed/distance time graph/velocity time graph/acceleration equation/equation for acceleration/deceleration/newtons first law/first law/newtons second law/second law'
     '/newtons third law/third law/inertia/terminal velocity/air resistance/drag/stopping distance/thinking distance/braking distance/momentum/conservation of momentum/force and momentum'
     '/rate of change of momentum/wave/waves/transverse wave/transverse/longitudinal wave/longitudinal/amplitude/wavelength/frequency/period of wave/time period/wave speed/wave equation/reflection'
     '/refraction/normal/electromagnetic spectrum/em spectrum/electromagnetic waves/radio waves/microwaves/infrared/visible light/ultraviolet/uv/x rays/x ray/gamma rays/lens/lenses/focal length'
     '/specular reflection/diffuse reflection/black body/black body radiation/ultrasound/echo sounding/sonar/seismic waves/p waves/s waves/hearing range/magnetic field/permanent magnet/induced magnet'
     '/magnetic materials/electromagnet/solenoid/motor effect/flemings left hand rule/left hand rule/electric motor/motor/generator effect/electromagnetic induction/generator/dynamo/alternator/transformer'
     '/transformers/microphone/loudspeaker/solar system/life cycle of star/star life cycle/nebula/main sequence star/main sequence/red giant/white dwarf/supernova/neutron star/orbit/orbits/satellite'
     '/satellites/red shift/redshift/cmbr/cosmic microwave background/force/forces/force equation/f ma/dark matter/dark energy/',
     '/prime number/prime numbers/factor/factors/prime factor decomposition/prime factorisation/hcf/highest common factor/lcm/lowest common multiple/square number/square numbers/cube number/cube numbers'
     '/reciprocal/surd/surds/rationalise denominator/rationalising/rational number/rational/irrational number/irrational/index laws/indices/laws of indices/negative index/negative indices/fractional index'
     '/fractional indices/standard form/significant figures/sig figs/sf/decimal places/dp/bounds/upper bound/lower bound/error interval/estimate/estimation/ratio/proportion/direct proportion'
     '/inverse proportion/percentage change/reverse percentage/reverse percentages/compound interest/simple interest/depreciation/expression/equation/equations/formula/identity/expand/expanding brackets'
     '/factorise/factorising/factorisation/difference of two squares/quadratic formula/discriminant/completing square/simultaneous equations/inequality/inequalities/nth term/arithmetic sequence'
     '/linear sequence/geometric sequence/quadratic sequence/fibonacci sequence/y mx c/straight line equation/gradient formula/y intercept/intercept/parallel lines/perpendicular lines/midpoint/turning point'
     '/roots/inverse function/composite function/pythagoras theorem/pythagoras formula/hypotenuse/sohcahtoa/trig ratios/sine rule/cosine rule/area of triangle/triangle area/area of rectangle'
     '/area of parallelogram/area of trapezium/trapezium/area of circle/circle area/circumference/arc length/sector/area of sector/volume of cuboid/volume of prism/prism/volume of cylinder/cylinder'
     '/volume of cone/cone/volume of sphere/sphere/volume of pyramid/pyramid/surface area/angles in triangle/angles in quadrilateral/angles on straight line/interior angles/sum of interior angles'
     '/exterior angles/alternate angles/corresponding angles/co interior angles/allied angles/vertically opposite angles/circle theorems/cyclic quadrilateral/tangent/chord/congruent/similar/similar shapes'
     '/transformation/transformations/enlargement/scale factor/bearing/bearings/loci/locus/column vector/vectors/magnitude of vector/relative frequency/experimental probability/expected frequency'
     '/mutually exclusive/independent events/independent/tree diagram/tree diagrams/venn diagram/venn diagrams/sample space/conditional probability/speed distance time/compound measures/circle equation'
     '/recurring decimal/recurring decimals/bodmas/bidmas/',
     '/natural hazard/natural hazards/hazard risk/tectonic plates/plates/constructive plate margin/constructive margin/divergent/destructive plate margin/destructive margin/convergent'
     '/conservative plate margin/conservative margin/plate margin/plate margins/margin/margins/plate boundary/plate boundaries/flood/floods/flooding/collision margin/subduction/focus/epicentre/epicenter/richter scale/magnitude'
     '/moment magnitude/primary effects/secondary effects/immediate responses'
     '/short term responses/long term responses/monitoring prediction protection planning/4 ps/tropical storm/tropical storms/cyclone/typhoon/storm surge/global atmospheric circulation/high pressure'
     '/low pressure/extreme weather/uk weather/weather and climate/weather vs climate/quaternary period/causes of climate change/mitigation/adaptation geography/adapting to climate change/food web'
     '/nutrient cycling/tropical rainforest/rainforest/deforestation causes/sustainable management/hot desert/hot deserts/desertification/cold environment/cold environments/tundra/permafrost/weathering'
     '/freeze thaw/freeze thaw weathering/erosion/hydraulic action/abrasion/attrition/solution/corrosion geography/transportation/longshore drift/deposition/constructive waves/destructive waves'
     '/headlands and bays/cave arch stack stump/stack/sea stack/arch/sea arch/stump/sea cave/wave cut platform/spit/bar/hard engineering/soft engineering/managed retreat/drainage basin/tributary/confluence/source/source of river/mouth/mouth of river'
     '/river mouth/long profile/meander/meanders/oxbow lake/waterfall/interlocking spurs/floodplain/levee/levees/estuary/hydrograph/flood hydrograph/lag time/discharge/glacial erosion/corrie/cirque/arete'
     '/pyramidal peak/u shaped valley/glacial trough/moraine/drumlin/urbanisation/rural urban migration/push factor/push factors/pull factor/pull factors/megacity/squatter settlement/informal settlement'
     '/slum/urban regeneration/brownfield site/greenfield site/sustainable city/sustainable urban living/urban sprawl/hic/lic/nee/development/gni per capita/gni/hdi/human development index'
     '/development indicators/demographic transition model/dtm/development gap/fairtrade/fair trade/aid/tnc/transnational corporation/multinational/globalisation/deindustrialisation/post industrial economy'
     '/north south divide/resource management/water stress/water insecurity/water transfer/energy mix/energy security/carbon footprint geography/food miles/agribusiness/fieldwork/primary data/secondary data'
     '/risk assessment/choropleth map/isoline map/grid reference/contour lines/contours/',
     '/average/averages/mean from table/estimated mean/modal class/interquartile range/iqr/quartile/quartiles/lower quartile/upper quartile/percentile/percentiles/outlier/outliers/variance/spread'
     '/measures of spread/dispersion/skew/skewness/population statistics/sample/sampling/sampling frame/census/random sampling/simple random sample/systematic sampling/stratified sampling/stratified sample'
     '/quota sampling/cluster sampling/opportunity sampling/convenience sampling/bias/qualitative data/quantitative data/discrete data/continuous data/categorical data/raw data/questionnaire'
     '/leading question/pilot study/control group/hypothesis/variable statistics/explanatory variable/response variable/frequency table/two way table/tally/bar chart/pie chart/pictogram/stem and leaf'
     '/stem and leaf diagram/line graph/time series/moving average/moving averages/frequency polygon/histogram/histograms/frequency density/cumulative frequency/box plot/box and whisker/scatter graph'
     '/scatter diagram/correlation/causation/line of best fit/interpolation/extrapolation/spearmans rank/spearmans rank correlation/pearsons/product moment correlation/pmcc/index number/index numbers'
     '/crude rate/standardised rate/probability scale/outcome/event/binomial distribution/binomial/normal distribution/quality assurance/control chart/reliability/validity/data cleaning/grouped data'
     '/class width/midpoint statistics/class midpoint/',
)
ASK = ("what", "whats", "is", "are", "was", "a", "an", "the", "define", "definition", "of", "explain", "describe", "meaning", "tell", "me", "about", "does",
       "do", "equation", "equations", "formula", "formulae", "for", "give", "state", "how", "you", "i", "calculate", "meant", "by", "please", "can", "could", "gcse",
       "biology", "chemistry", "physics", "maths", "math", "geography", "statistics", "stats", "word", "term", "key", "in", "find", "show", "info", "on")
END = ("mean", "means", "is", "are", "please", "stand", "stands", "for", "in", "gcse", "biology", "chemistry", "physics", "maths", "geography", "statistics", "work", "works", "do", "does", "happen", "used", "made")
OK = ("function", "functions", "role", "job", "purpose", "structure", "definition", "equation", "formula", "unit", "units", "example", "examples", "symbol", "meaning",
      "process", "use", "uses", "used", "cause", "causes", "effect", "effects", "happen", "happens", "difference", "between", "type", "types", "rule", "law", "test",
      "gcse", "biology", "chemistry", "physics", "maths", "geography", "statistics", "work", "works", "calculate", "what", "why", "how", "does", "doe", "the", "and")
def close(a, b):  # one letter wrong, missing, extra or two swapped
    if a[0] != b[0] or abs(len(a) - len(b)) > 1: return False
    if len(a) < len(b): a, b = b, a
    i = 0
    while i < len(b) and a[i] == b[i]: i += 1
    return a[i + 1:] == b[i + (len(a) == len(b)):] or len(a) == len(b) and a[i + 2:] == b[i + 2:] and a[i:i + 2] == b[i + 1:i + 2] + b[i:i + 1]
def where(k):  # the file holding key k, or None
    for i in range(len(K)):
        if "/" + k + "/" in K[i]: return i
def get(i, k, w):  # load file i, find key k's entry, free the file. w: other words asked, which must fit the entry
    n, out = F[i], None
    try:
        for e in __import__(n).D:
            j = e.index("|")
            if "/" + k + "/" in "/" + e[:j] + "/":
                d = e[j + 1:].lower()
                t = e[:j].split("/"); t = t[0] if len(t[0]) > 4 else max(t, key=len)  # (its name, said first)
                if not [x for x in w if x not in OK and len(x) > 2 and x[:4] not in d]: out = "/" + e[:j] + "/=" + t[0].upper() + t[1:] + ": " + e[j + 1:]
                break
    finally:
        try:
            import sys, gc; del sys.modules[n]; gc.collect()
        except Exception: pass
    return out
def near(x):  # key words one typo away from x (chat.py may have "fixed" a word it didn't know, eg margin -> martin)
    out = []
    for k in K:
        for v in k.replace("/", " ").split():
            if v != x and len(v) > 3 and v not in out and close(x, v): out.append(v)
    return out
def find(s):  # the dictionary entry ('/key/=definition') for a question like "what is osmosis", "define isotope", "equation for power"; or None
    q = ""
    for c in s.lower(): q += c if c.isalpha() or c.isdigit() else " "
    w = [x for x in q.split() if x not in ("a", "an", "the")]; n = len(q.split())
    while w and (w[0] in ASK or w[:2] == ["mean", "by"]): w = w[1:]  # (chat.py reads meant as mean)
    while len(w) > 1 and w[-1] in END: w = w[:-1]
    if not w or len(w) > 8: return None
    asked, q = len(w) < n, " ".join(w)
    e = [q + " equation", "equation for " + q, q + " formula"] if "equation" in s or "formula" in s else []
    for k in e + [q, " ".join([x[:-1] if len(x) > 3 and x[-1] == "s" and x[-2] != "s" else x for x in w]), q.replace(" ", "")]:
        i = where(k)
        if i is not None: return get(i, k, [])
    if len(w) < 4 or asked:  # a typo?
        for j in range(len(w)):
            for v in near(w[j]) if len(w[j]) > 3 else ():
                k = " ".join(w[:j] + [v] + w[j + 1:]); i = where(k)
                if i is not None: return get(i, k, [])
    if not asked: return None
    best, bi, T = "", 0, " " + q + " "
    for i in range(len(K)):
        for k in K[i].split("/"):
            if len(k) > len(best) and len(k) > 2 and (" " + k + " " in T or " " + k + "s " in T): best, bi = k, i
    return get(bi, best, [x for x in w if x not in best.split() and x[:-1] not in best.split()]) if best else None
