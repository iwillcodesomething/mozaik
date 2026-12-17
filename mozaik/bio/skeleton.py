"""Whole-brain skeleton: every major region as a small population of
spiking neurons, wired along known anatomical pathways.

Breadth before depth (docs/GERCEKCILIK.md section 5). Each model neuron
stands for millions of real ones; population sizes keep rough proportions
only where that matters for the circuit. Every projection carries the
anatomical source it is based on; strengths are hand-set in this first
version and will be replaced by atlas-derived values (docs/VERI.md).

Loops that work end to end in this version
  * sensory thalamus -> sensory cortex -> PFC / striatum
  * cortico-basal ganglia-thalamo-cortical action selection with direct,
    indirect and hyperdirect pathways, one channel per action
  * reward -> lateral hypothalamus -> VTA dopamine; ventral striatum value
    -> dopamine through a fast disinhibitory route (ventral pallidum) and
    a slow inhibitory route (striosomal GABA-B), so dopamine follows the
    temporal difference of value plus reward
  * hippocampal time cells after each cue (cue-specific sequences)
  * dopamine-modulated STDP at corticostriatal and hippocampo-striatal
    synapses (D1 with dopamine, D2 against it)

Wired and active but not yet learning: amygdala, cerebellum, hypothalamic
stress output, locus coeruleus, raphe, pedunculopontine nucleus, basal
forebrain.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

import numpy as np

from .engine import Network, Population

N_ACT = 2         # action channels
N_STIM = 4        # stimulus channels
N_BINS = 24       # time-cell bins per stimulus (50 ms each)
BIN_MS = 50
RELAX_MS = 120_000.0  # corticostriatal weights drift back over ~2 minutes (synaptic homeostasis)
DA_DEADZONE = 0.5   # low-affinity D1 receptors: only clear bursts count (Dreyer et al. 2010)
DA_DEADZONE_DIP = 0.3   # high-affinity D2 receptors: smaller dips count too
DA_TAU_DIP = 300.0      # ...but only when they last (slow D2 unbinding)
DA_CAP = 5.0
DA_DIP_GAIN = 3.0
DA_TAU_LEVEL = 100.0   # striatal reuptake ~100 ms (Garris et al. 1994)
# lateral habenula pathway (negative prediction error)
LHB_VP_W = 0.03
LHB_RMTG_W = 0.03
LHB_DELAY = 50
# corticostriatal eligibility: "stdp" (pre-post minus post-pre) or "coinc"
# (pre-before-post coincidence only; dopamine alone sets the sign, as in
# Yagishita 2014 / Shindou 2019)
STR_ELIG = "coinc"
# striatal eligibility lasts ~0.3-2 s (Yagishita et al. 2014); a long trace
# carries credit over into the next trial
STR_TAU_ELIG = 500.0
STR_SOFT = True
# sensory input alone keeps MSNs below threshold; with the motor efference
# copy of the chosen action (Fee 2012) only that channel fires, so only it
# gets credit for the outcome
STR_CTX_W = 0.02
# learned reward expectation in VTA GABA neurons
INPUT_SPREAD = 0.0   # 0.6 weakened and scattered the first reward burst; kept as an option
EXP_W0 = 0.004
# reward drive to dopamine cells: unexpected reward should raise the
# population from ~4 Hz to ~15-20 Hz for ~100 ms (Schultz 1998)
LH_DA_W = 0.15
EXP_WMAX = 0.3   # 0.2 until KARARLAR #98: with the habenula pallidum on, the expectation saturated and left +2-4 Hz dopamine at the expected reward
EXP_LR = 2e-5
EXP_RULE = "pre"
EXP_DELAY = 100
EXP_TAU_ELIG = 50.0
EFF_GAIN = 1.0   # stronger loop gain made one channel stay on at rest (bistable)
# --- frustrative nonreward: the missing reward has to reach the motor loop ---
# A reward that fails to arrive is heard loudly by the lateral habenula
# (+5.7 Hz) and the RMTg (+11.2 Hz), and the dopamine dip that follows lowers
# motor drive, so the next response comes later. Amsel (1958) measured the
# opposite: it comes sooner. The arousal arm is what is missing. The habenula
# projects to the parabrachial nucleus (Herkenham & Nauta 1979), which
# projects to the central amygdala (Bernard & Besson 1990; Han et al. 2015),
# which drives the locus coeruleus through CRF (Valentino 2008), whose
# noradrenaline raises cortical excitability for as long as it is released
# (Foote & Morrison 1987; Berridge & Waterhouse 2003). Off by default until
# the measurement says it works (KARARLAR #123).
FRUST_ON = False
FRUST_PBN_N = 25        # parabrachial nucleus, about the size of the LC here
FRUST_PBN_BIAS = 0.5    # sits below threshold so only a change in LHb gets through
FRUST_PBN_NOISE = 2.0
FRUST_LHB_PBN_W = 0.08  # LHb -> PBN
FRUST_PBN_DEP_U = 0.0   # share of the synapse's resources each spike uses up
FRUST_PBN_DEP_TAU = 400.0
FRUST_PBN_CEA_W = 0.06  # PBN -> CeA
# Noradrenaline read through a filter that outlives the trial: the outcome and
# the next go are about 800 ms apart (OUTCOME_MS + AFTER_MS), and the learning
# filter (200 ms) is far too quick to carry anything across that gap.
FRUST_NE_TAU = 700.0
FRUST_NE_DEADZONE = 0.5
FRUST_M1_GAIN = 0.0     # tonic input added to the motor cortex per unit of NE
# A predicted reward that fails to arrive makes dopamine dip below its own
# baseline, and a D2 receptor is inhibitory, so less dopamine leaves the
# indirect-pathway cell easier to fire and the next movement comes later
# (Gerfen & Surmeier 2011; Frank 2005). At rest nothing is predicted, so there
# is no dip and this adds nothing: that is what the parabrachial wiring could
# not do, because the habenula fires as fast at rest as it does on an omission.
FRUST_D2_GAIN = 0.0     # input added to the indirect pathway per unit of DA dip
# The locus coeruleus fires to an unexpected event, a reward that fails to
# arrive among them (Aston-Jones & Bloom 1981; Bouret & Sara 2004). In this
# brain the only signal that tells an omission from rest is the dopamine dip:
# the habenula fires at 22 Hz either way, so no threshold downstream of it can
# separate the two. So the dip is what drives the nucleus here. That is a short
# cut across the route the dip itself travels (habenula, rostromedial
# tegmentum, midbrain), taken because the nucleus's response to an omission is
# itself a measured finding while this chain's own wiring is not.
FRUST_LC_GAIN = 0.0     # input added to the locus coeruleus per unit of DA dip

NE_TONIC_HZ = 2.0   # locus coeruleus tonic firing (Aston-Jones & Bloom 1981)
# Noradrenaline is cleared more slowly than striatal dopamine, so the level read
# by amygdala synapses is a smoothed rate; brief synchronous LC volleys at rest
# and the orienting response to a tone stay below the dead zone, the strong
# burst after a foot shock does not (Johansen 2014). Tuned (see holdout.py).
NE_TAU_LEVEL = 200.0
NE_DEADZONE = 6.0
# a foot shock drives the locus coeruleus strongly (Aston-Jones & Cohen 2005)
SHOCK_LC = 1.5
# Fear extinction (KARARLAR #78). Extinction is new learning that inhibits fear
# rather than erasing it (Bouton 2004; Milad & Quirk 2002): tone -> IL synapses
# strengthen Hebbian-style when the tone drives IL hard, which happens when the
# tone drives the basolateral amygdala (a feared tone). IL -> ITC -| CeA.
EXT_ON = True
# Stopping (KARARLAR #79): STN pauses all actions; arkypallidal GPe cells then
# cancel the started go process in striatum (pause-then-cancel, Schmidt 2013).
ARKY_ON = True
STOP_W = 0.2           # rIFG -> STN weight (tuned for the stop task)
STOP_STRENGTH = 6.0    # drive to the auditory thalamus while the stop tone is on
HB_EP_ON = True        # habenula-projecting pallidum (EP / GPh): value cues silence it, reward silences it, omission lets it rebound (KARARLAR #97)
HB_EP_W = 0.2          # EP -> LHb (tuned for E1-01/02, KARARLAR #97)
HB_LH_EP_W = 0.15      # reward (LH) -| EP, slow GABA-B so the pause outlasts the 100 ms reward (tuned, KARARLAR #97)
HB_LH_EP_SYN = "gaba_b"
HB_EP_EXPECT = True    # EP learns the expected reward time from hippocampal time cells (same rule as VTA GABA)
HB_VS_EP_W = 3.2       # value (striosome / VS) -| EP: reward cues silence EP (Hong & Hikosaka 2008; tuned, KARARLAR #97)
HB_VP_LHB = True       # ventral pallidum -| LHb (disinhibition route, KARARLAR #87)
HB_EP_BIAS = 20.0      # EP tonic input: EP / GPh habenula cells fire tonically (Hong & Hikosaka 2008); about 6 Hz at rest here
HB_LHB_SHIFT = -4.26   # LHb tonic input lowered by this much with EP on, so LHb rests near 20 Hz again
AUD_STOP_ON = True     # stop signal is a tone: MGN -> A1 -> right IFG
AUD_IFG_W = 0.1        # A1 -> rIFG weight (tuned for the stop task)
ARKY_IN_W = 0.03
ARKY_OUT_W = 0.1
ARKY_BIAS = -4.0   # quiet at rest (Mallet 2016: few Hz), recruited by the STN stop burst
EXT_W0 = 0.003
EXT_WMAX = 0.15
EXT_LR = 3e-5
EXT_CA_THRESH = 2.0
# A tone -> IL synapse is tagged only while the cortical cell is busy with a
# cue: at rest CTX_sens fires 3 Hz by design, and without this threshold those
# background spikes tag the synapse every second, so the small positive
# dopamine signal of a resting brain drives the weight to its ceiling and IL
# silences the amygdala (KARARLAR #122). The value is measured, not guessed:
# at rest 10% of the cells pass a calcium of 1 and 0.3% pass 2, while a cue is
# on 81% pass 1, 64% pass 2 and 45% pass 3. At 3 the background tags nothing
# and nearly half of the cue's synapses are still tagged.
EXT_PRE_CA = 3.0
# KARARLAR #88: extinction learning is gated by dopamine (Luo 2018: blocking
# VTA dopamine during extinction blocks it). "hebb" keeps the old coincidence rule.
EXT_RULE = "da"
EXT_LR_DA = 1e-4     # tone -> IL, three-factor (tuned on the tuning seeds, scale 3)
EXT_ELIG = "pre"
SHOCK_LHB = 3.0   # shock drive to lateral habenula: aversive events pause most dopamine
                  # cells (Ungless 2004; Brischoux 2009); at 0,5 the shock did not dip dopamine at all
EXT_RELAX = 60000.0   # tone -> IL weights drift back over ~1 min unless used (heterosynaptic balance)
# A tone that warns of a shock should pause dopamine, not raise it
# (Mirenowicz & Schultz 1996; Matsumoto & Hikosaka 2009). In this model it did
# the opposite: dopamine stayed 1.5-2 Hz above its tonic level all through the
# tone, so the tone -> infralimbic synapses that carry extinction grew during
# conditioning and were near their ceiling before extinction began
# (KARARLAR #103). The missing piece is the route by which a warning cue
# reaches the lateral habenula. An earlier try taught that link from dopamine
# itself and would not settle (KARARLAR #101); here it learns from the shock's
# own noradrenaline burst, the same teaching signal that already works for the
# tone -> amygdala fear link.
FEAR_LHB_ON = True
FEAR_LHB_W0 = 0.0     # sıfırdan başlar: şoksuz görevlerde hiç girdi vermesin (KARARLAR #111)
FEAR_LHB_WMAX = 0.08
FEAR_LHB_LR = 2e-5

# Sönme öğrenmesinin vetosu (KARARLAR #108'in sonraki adımı): ses -> IL bağı
# sesin kendi uyarılma patlamasıyla koşullanma sırasında da güçleniyordu. Bu
# düzenekte bağ, ses uygunken sabit bir sürücüyle güçlenir; şokun dopamini
# çökertmesi (0,3-1,7 Hz, taban ~4,7 Hz) bu güçlenmeyi iptal eder. Yani
# "şok gelmediyse öğren" kuralı, rahatlama sinyalini beklemeden kurulur.
EXT_VETO_ON = True
EXT_VETO_DRIVE = 0.30    # ses uygunken sabit öğrenme sürücüsü
EXT_VETO_DIP = 0.05      # dopamin çöküşünün ölü bölgesi (tabanın oranı olarak)
EXT_VETO_TAU_DIP = 200.0 # çöküş ~200 ms'lik bir süzgeçten okunur
EXT_VETO_BINS = (18, 20)  # şokun beklediği an: 24 kutudan 18. ve 19. (900-1000 ms)
EXT_VETO_W = 0.004        # zaman hücreleri -> IL başlangıç ağırlığı
EXT_VETO_LR = 2e-4        # bu bağın öğrenme hızı
EXT_VETO_TAU_TONIC = 10000.0  # vetonun karşılaştırma tabanının uyum süresi (ms)

# Rahatlama hücreleri: şokun beklendiği anda ateşler, şok geldiyse susar.
REL_ON = True
REL_N = 20             # rahatlama hücresi sayısı (ölçekle çarpılır)
REL_BIAS = -1.0        # girdisiz sessiz dursunlar
REL_TIME_W = 0.05      # şokun beklendiği andaki zaman hücreleri -> rahatlama (KARARLAR #113)
REL_RMTG_W = 0.05      # RMTg -| rahatlama: şokun GABA patlaması hücreleri susturur
REL_DA_W = 0.03        # rahatlama -> dopamin hücreleri
REL_LHB_W = 0.0        # LHb -> rahatlama; kapı olarak denendi, işe yaramadı (KARARLAR #113)
REL_TONIC_HZ = 1.0     # "rahatlama" modülatörünün karşılaştırma tabanı
REL_DEADZONE = 3.0     # ölü bölge: koşullanmadaki 1 Hz sızıntı sinyal saymasın (KARARLAR #114)
EXTN_REL_MOD = True    # ses -> sönme hücresi bağı dopamin yerine rahatlamayı okusun
EXTN_PER_CUE = True    # her ipucu için ayrı sönme hücresi kümesi (Herry 2008 seçiciliği)
# Her ipucunun bazolateral amigdalada kendi korku hücreleri (KARARLAR #114). Sönme
# çalışıyordu ama bütün sesleri birden söndürüyordu, çünkü korku tek bir merkezi
# amigdala hızıydı. Burada her ses bazolateral amigdalanın kendi payına bağlanıyor
# ve o ipucunun sönme hücreleri yalnız o payı, yerel ara nöronlar üzerinden
# susturuyor (Herry 2008; Trouche 2013; Amano 2010 ITC yolunun yerel karşılığı).
FEAR_PER_CUE = True    # ipucuna özgü korku hücreleri; EXT_NEURONS ve EXTN_PER_CUE ister
FEAR_FS_N = 10         # ipucu başına yerel ara nöron sayısı (ölçekle çarpılır)
FEAR_FS_BIAS = -1.0    # girdisiz sessiz dursunlar (ara nöron tonik ateşlerse korku hiç kurulmuyor)
FEAR_FS_W = 0.06       # sönme hücreleri -> o ipucunun yerel ara nöronları
FEAR_FS_BLA_W = 1.00   # yerel ara nöronlar -| o ipucunun korku hücreleri
EXT_REL_MOD = False    # ses -> IL öğrenmesi dopamin yerine rahatlama hücrelerini okusun
EXT_REL_LR = 2e-4      # o bağın öğrenme hızı
# Extinction neurons in the basolateral amygdala (KARARLAR #108). Herry 2008
# found two kinds of cell there: "fear neurons", whose tone response grows with
# conditioning, and "extinction neurons", whose tone response appears only
# after extinction and which need the infralimbic cortex. The old model had no
# population whose tone response grows during extinction, so the tone -> IL
# synapses had to carry all of it and were already near their ceiling when
# conditioning ended (KARARLAR #103). These cells are quiet at rest, wake with
# infralimbic input, and learn the tone from the relief burst of dopamine at
# the moment the shock does not come (Salinas-Hernandez 2018).
EXT_NEURONS = True
EXTN_N = 40            # extinction neurons (the fear cells are the 80 in BLA)
EXTN_BIAS = -1.0       # quiet without infralimbic drive
EXTN_W0 = 0.003
EXTN_WMAX = 0.15
EXTN_LR = 2e-4         # tone -> extinction neurons, three-factor on dopamine
EXTN_TAU_ELIG = 1500.0 # the tone must still be eligible when the shock fails to come
EXTN_IL_W = 0.00       # IL -> extinction neurons (Senn 2014)
EXTN_ITC_W = 0.00      # extinction neurons -> ITC -| CeA (Herry 2008; Amano 2010)
# How busy the cue's cortical cells must be for their spikes to tag the
# tone -> extinction-cell synapse. Measured at scale 3: the playing cue's
# cortex sits at 3,07 on this trace, a silent one at 0,03 and background at
# 0,32, so a threshold near 1 keeps every cue but the playing one out of the
# learning. 0 means no gate and leaves the network bit for bit as it was.
EXTN_PRE_CA = 1.0

# Ceiling on a cue -> lateral amygdala synapse. Measured at scale 3 after the
# table's own 12 pairings: every thalamic synapse and half the cortical ones
# sit exactly on this ceiling, so more training cannot raise the response and
# the conditioned ratio stops at about 1,9 (the finding asks for 2). A tuned
# value: fit on the tuning seeds, judged on the held-out group (KARARLAR #118).
FEAR_W_MAX = 0.12
BLA_IL_W = 0.02
IL_ITC_W = 0.05
ITC_CEA_W = 0.06

# How far the human atlas table gets to pull a connection's weight away from
# the value the literature gave it (mozaik/veri/atlas.py). 0: nothing changes
# and the build is bit-identical; 1: the atlas sets the relative strengths
# outright among the pairs it is allowed to speak for.
#
# It stays at 0, and the reason is measured, not cautious. At 1, with the
# atlas already restricted to the nine cortical regions it can speak for on
# its own, the table fell from 17/26 to 13/26 in both groups: seeing another's
# pain, the two conscience findings and three of the four stopping findings
# all broke. The damage is one-sided and it has one cause. The atlas measures
# fibre bundles, and a short, thin or midline-crossing bundle is
# systematically under-counted, so the four connections it wanted to cut to a
# quarter were exactly A1 -> rIFG, AI <-> ACC and STS -> ACC: the inputs those
# three circuits are built on. Our one projection also stands for a whole
# polysynaptic chain, which no fibre count between its two endpoints can
# measure. A gain somewhere in between would only be a number fitted to keep
# our own table green, which is the opposite of the point.
#
# So measured human connectivity is a prior for connections the literature
# does not pin down, not a correction to ones it does. Nothing in the brain is
# in that state today, which is why the gain is 0; the next region we add
# without a published weight is where the table earns its keep (KARARLAR #124).
ATLAS_W = 0.0
# Action learning (actor) vs value learning (critic), KARARLAR #106. The
# cortico-striatal synapses of the action channels carry D1 receptors of low
# affinity, so only a large burst drives their potentiation (Dreyer 2010;
# Frank 2005); the value pathway reads smaller changes. With one dead zone for
# both, a fully predicted reward still taught the action channels, so whichever
# channel was chosen first kept growing (KARARLAR #95). 0 = the old behaviour.
DA_DEADZONE_ACT = 1.5
# Homeostatic balance of the action channels (KARARLAR #106). Each channel is
# wired alike but drawn separately, so one can rest much louder than the other
# (seed 3: M1 15.7 Hz against 5.4 Hz); the choice is the loudest motor channel,
# so such a brain can never pick the quieter side. Real neurons hold their
# average rate near a set point by changing their own excitability
# (Turrigiano 2008); here that is done once, while the brain is built: a few
# rounds of measuring each channel at rest and moving its cells' tonic input
# toward the channels' mean rate. 0 rounds = off (the earlier behaviour).
CHAN_HOMEO = 3
CHAN_HOMEO_MS = 1500      # ms measured per round
CHAN_HOMEO_GAIN = 0.35    # tonic-input change per Hz of error
CHAN_HOMEO_POPS = ("M1", "STR_D1", "STR_D2")
DA_TONIC_HZ = 4.0   # tonic dopamine firing (Grace & Bunney 1984; Schultz 1998)
# Empathy for pain (E2, KARARLAR #105). Own pain reaches S1 (sensory) and the
# anterior insula / anterior cingulate (affective); a face showing pain reaches
# the superior temporal sulcus. STS -> AI / ACC synapses start weak and grow by
# coincidence (Hebbian) when a pain face is seen while the brain itself hurts,
# as in early life (Keysers & Gazzola 2014). No output to the rest of the brain
# yet, so every other finding is unchanged.
EMP_ON = True
EMP_FACES = 2            # STS face channels: 0 = pain expression, 1 = neutral face (never paired with pain)
EMP_W0 = 0.01            # STS -> AI / ACC starting weight
EMP_WMAX = 0.2
EMP_LR = 2e-5
EMP_CA_THRESH = 2.0
EMP_NOC_S1_W = 0.08      # nociceptive thalamus -> S1
EMP_NOC_AFF_W = 0.06     # nociceptive thalamus -> AI and ACC
EMP_LHB_SHIFT_PER_W = -20.0   # LHb tonic input change per unit of EMP_LHB_W (keeps LHb near 22 Hz at rest)
EMP_LHB_W = 0.0        # E3 trial (off): ACC -> lateral habenula, so seen pain becomes an aversive teaching signal
# --- vicdan: habenuladan dorsal rafeye serotonin yolu (KARARLAR #128) ---
# Ölçüm: zarar gören yüz LHb'yi 11 -> 23 Hz, RMTg'yi 7 -> 29 Hz'e çıkarıyor, ama
# dopamin %3 düşüyor. VTA dopamin hücresi dinlenmede zaten ~4 Hz'de, yani taban
# seviyesinde; ödül sırasında da 35 Hz'de doymuş. Dolayısıyla ceza sinyalini
# dopamin duraklamasıyla taşımak bu ölçekte işlemiyor (KARARLAR #128). LHb ayrıca
# dorsal rafeye yansır (Sego 2014; Zhou 2017) ve serotonin, dopaminin karşıtı
# olarak ceza öğrenmesini taşır (Daw, Kakade & Dayan 2002; Cools 2008): ceza
# sinyali seçilen kolun "git" sinapsını buradan zayıflatır.
# Ölçüm: D2 (kaçınma) yolunu güçlendirmek ters çalıştı, zarar kolu arttı;
# bu iskelette STN her kolun GPi'sini birden sürdüğü için D2'nin işareti
# davranışta net değil. D1'i zayıflatmak tek anlamlı kaldıraç (KARARLAR #128).
VICDAN_5HT_LR = 2e-5     # ayar tohumlarında seçildi (KARARLAR #128)
DRN_TONIC_HZ = 2.0       # modülatörün karşılaştırma tabanı; DRN zaten iskelette var
DRN_DEADZONE = 1.0       # ölü bölge: nötr yüzün yarım sinyali geçmesin
DRN_TAU_LEVEL = 200.0    # serotonin temizlenmesi dopaminden yavaş
DRN_LHB_W = 0.05         # LHb -> dorsal rafe
EMPATI = 1.0             # trait slider (KARARLAR #105): scales how strongly seen pain is linked to own pain;
                         # 1 = typical, near 0 = callous (Decety 2013: reduced insula response to others' pain)

import json
import os

_RATES_FILE = os.path.join(os.path.dirname(__file__), "rates.json")
RATE_BIAS: Dict[str, float] = {}
if os.path.exists(_RATES_FILE):
    RATE_BIAS.update(json.load(open(_RATES_FILE)))


def _rates_for(s):
    """Tonic inputs for network scale ``s``. A larger network gives each neuron
    more, weaker inputs, so input fluctuations shrink and the tonic input that
    keeps resting rates unchanged differs: tools/tune_bio_rates.py --scale
    writes one file per scale (rates_s3.json etc.)."""
    if s == 1.0:
        return RATE_BIAS
    f = os.path.join(os.path.dirname(__file__), f"rates_s{s:g}.json")
    if not os.path.exists(f):
        return RATE_BIAS
    return {**RATE_BIAS, **json.load(open(f))}


def _pop_table(s=1.0, vicdan=None):
    """Population table with tonic inputs set by tools/tune_bio_rates.py."""
    t = _default_table(s)
    rb = _rates_for(s)
    out = {k: (r, n, c, rb.get(k, b), rb.get(k + "@noise", no)) for k, (r, n, c, b, no) in t.items()}
    if HB_EP_ON:   # set by hand, not by tools/tune_bio_rates.py (KARARLAR #97)
        r, n_, c, b, no = out["EP_hb"]
        out["EP_hb"] = (r, n_, c, rb.get("EP_hb", HB_EP_BIAS), no)
        r, n_, c, b, no = out["LHb"]
        out["LHb"] = (r, n_, c, b + HB_LHB_SHIFT, no)
    w_vic = EMP_LHB_W if vicdan is None else vicdan
    if EMP_ON and w_vic > 0:
        # tonic ACC input would raise LHb's resting rate; lower its tonic
        # input so it rests where it did (measured: -6 at 0.3, tohum 0-1)
        r, n_, c, b, no = out["LHb"]
        out["LHb"] = (r, n_, c, b + EMP_LHB_SHIFT_PER_W * w_vic, no)
    return out


# population name -> (region, n, cell, bias, noise)
def _default_table(s=1.0):
    def n(x):
        return max(4, int(round(x * s)))
    t = {}
    for k in range(N_STIM):
        t[f"TH_sens_{k}"] = ("Talamus (duyusal röle)", n(30), "TC", -2.0, 2.0)
        t[f"CTX_sens_{k}"] = ("Duyu korteksi", n(60), "RS", 1.2, 3.0)
    t["CTX_sens_FS"] = ("Duyu korteksi", n(60), "FS", 2.0, 2.0)
    t["PFC"] = ("Prefrontal korteks", n(240), "RS", 1.2, 3.0)
    t["PFC_FS"] = ("Prefrontal korteks", n(60), "FS", 2.0, 2.0)
    t["rIFG"] = ("Sağ alt frontal korteks", n(40), "RS", 0.8, 3.0)
    for a in range(N_ACT):
        t[f"M1_{a}"] = ("Motor korteks", n(60), "RS", 1.0, 3.0)
        t[f"STR_D1_{a}"] = ("Striatum (D1, doğrudan yol)", n(80), "MSN", -1.0, 3.0)
        t[f"STR_D2_{a}"] = ("Striatum (D2, dolaylı yol)", n(80), "MSN", -1.0, 3.0)
        t[f"GPe_{a}"] = ("Globus pallidus dış", n(30), "PACE", 6.5, 2.0)
        t[f"STN_{a}"] = ("Subtalamik çekirdek", n(20), "RS", 6.0, 2.0)
        t[f"GPi_{a}"] = ("Globus pallidus iç / SNr", n(30), "PACE", 7.0, 2.0)
        t[f"TH_mot_{a}"] = ("Talamus (motor, VA/VL)", n(30), "TC", -1.0, 2.0)
    t["M1_FS"] = ("Motor korteks", n(40), "FS", 2.0, 2.0)
    t["STR_FSI"] = ("Striatum (hızlı ateşleyen ara nöron)", n(30), "FS", 1.0, 2.0)
    t["VS"] = ("Ventral striatum (akumbens)", n(120), "MSN", -0.5, 3.0)
    t["VP"] = ("Ventral pallidum", n(40), "PACE", 6.0, 2.0)
    t["VTA_DA"] = ("VTA / SNc dopamin", n(60), "DA", 1.6, 2.0)
    t["VTA_GABA"] = ("VTA GABA", n(30), "FS", 1.5, 2.0)
    t["LH"] = ("Lateral hipotalamus", n(40), "RS", 0.5, 2.0)
    t["LHb"] = ("Lateral habenula", n(40), "RS", 2.0, 2.0)
    t["RMTg"] = ("RMTg (VTA kuyruğu, GABA)", n(30), "FS", 1.0, 2.0)
    if REL_ON:
        t["Rahatlama"] = ("Rahatlama hücreleri (şok gelmedi sinyali)", n(REL_N), "RS", REL_BIAS, 2.0)
    if HB_EP_ON:
        t["EP_hb"] = ("Habenulaya yansıyan pallidum (EP / GPh)", n(30), "RS", 2.0, 2.0)
    t["PVN"] = ("Hipotalamus (PVN, stres)", n(30), "RS", 0.5, 2.0)
    if FRUST_ON:
        t["PBN"] = ("Parabrakiyal çekirdek", n(FRUST_PBN_N), "RS", FRUST_PBN_BIAS, FRUST_PBN_NOISE)
    for k in range(N_STIM):
        t[f"HPC_time_{k}"] = ("Hipokampus (zaman hücreleri, CA1)", n(10) * N_BINS, "RS", 0.0, 1.0)
    t["HPC_CA3"] = ("Hipokampus (CA3)", n(100), "RS", 0.8, 3.0)
    t["BLA"] = ("Amigdala (bazolateral)", n(80), "RS", 0.8, 3.0)
    t["CeA"] = ("Amigdala (merkezi, GABA)", n(40), "MSN", 0.0, 3.0)
    t["CB_GrC"] = ("Beyincik (granül hücreleri)", n(200), "RS", 0.5, 3.0)
    t["CB_PC"] = ("Beyincik (Purkinje)", n(30), "PC", 1.5, 2.0)
    t["CB_DCN"] = ("Beyincik (derin çekirdekler)", n(30), "RS", 5.0, 2.0)
    t["IO"] = ("Alt zeytin çekirdeği", n(20), "RS", 0.0, 2.0)
    t["LC"] = ("Locus coeruleus (noradrenalin)", n(30), "RS", 1.0, 2.0)
    t["DRN"] = ("Dorsal raphe (serotonin)", n(30), "RS", 1.0, 2.0)
    t["PPN"] = ("Pedunkulopontin çekirdek", n(30), "RS", 1.0, 2.0)
    t["BF"] = ("Bazal önbeyin (asetilkolin)", n(30), "RS", 1.0, 2.0)
    if ARKY_ON:
        t["GPe_A"] = ("Globus pallidus dış (arkipallidal hücreler)", n(30), "FS", ARKY_BIAS, 2.0)
    if AUD_STOP_ON:
        t["MGN"] = ("Talamus (işitsel, medial genikulat)", n(30), "TC", -2.0, 2.0)
        t["A1"] = ("İşitsel korteks", n(60), "RS", 1.2, 3.0)
    if EXT_ON:
        t["IL"] = ("vmPFC (infralimbik korteks)", n(40), "RS", 0.876, 3.0)
        t["ITC"] = ("Amigdala ara hücreleri (ITC, GABA)", n(30), "FS", 1.465, 2.0)
        if EXT_NEURONS:
            if EXTN_PER_CUE:
                for _k in range(N_STIM):
                    t[f"BLA_ext_{_k}"] = (f"Amigdala (bazolateral, {_k}. ipucunun sönme hücreleri)",
                                          n(EXTN_N), "RS", EXTN_BIAS, 3.0)
            else:
                t["BLA_ext"] = ("Amigdala (bazolateral, sönme hücreleri)", n(EXTN_N), "RS", EXTN_BIAS, 3.0)
            if FEAR_PER_CUE:
                for _k in range(N_STIM):
                    t[f"BLA_FS_{_k}"] = (f"Amigdala (bazolateral, {_k}. ipucunun ara nöronları)",
                                         n(FEAR_FS_N), "FS", FEAR_FS_BIAS, 2.0)
    if EMP_ON:
        t["TH_noc"] = ("Talamus (ağrı yolu, VPL / VMpo / MD)", n(30), "TC", -2.0, 2.0)
        t["S1"] = ("Birincil somatosensoriyel korteks", n(60), "RS", 1.2, 3.0)
        t["AI"] = ("Ön insula", n(60), "RS", 1.2, 3.0)
        t["AI_FS"] = ("Ön insula (ara nöronlar)", n(20), "FS", 2.0, 2.0)
        t["ACC"] = ("Ön singulat / orta singulat (aMCC)", n(60), "RS", 1.2, 3.0)
        t["ACC_FS"] = ("Ön singulat (ara nöronlar)", n(20), "FS", 2.0, 2.0)
        for k in range(EMP_FACES):
            t[f"STS_{k}"] = ("Üst temporal oluk (yüz ifadesi)", n(40), "RS", 0.0, 2.0)
    return t


@dataclass
class Skeleton:
    net: Network
    scale: float
    time_chains: Dict[int, List[np.ndarray]] = field(default_factory=dict)
    # how strongly each cell takes an external input: real inputs reach
    # cells unevenly, and a perfectly even step makes a whole population
    # fire in lockstep volleys
    in_gain: Dict[str, np.ndarray] = field(default_factory=dict)

    def _g(self, name):
        return self.in_gain.get(name, 1.0)

    # ------------------------------------------------------------------
    def pop(self, name) -> Population:
        return self.net.pops[name]

    def regions(self):
        out = {}
        for p in self.net.pops.values():
            out.setdefault(p.region, []).append(p.name)
        return out

    # --- task interface -------------------------------------------------
    def stimulus(self, k, strength=6.0):
        """Drive the sensory thalamus channel of stimulus k for this step."""
        self.pop(f"TH_sens_{k}").ext += strength * self._g(f"TH_sens_{k}")

    def start_cue(self, k, strength=25.0):
        """Kick the first bin of the cue's hippocampal time-cell chain."""
        first = self.time_chains[k][0]
        self.pop(f"HPC_time_{k}").ext[first] += strength

    def reward(self, amount=1.0, strength=5.0):
        self.pop("LH").ext += strength * amount * self._g("LH")

    def shock(self, strength=10.0):
        self.pop("BLA").ext += strength
        self.pop("PVN").ext += strength * 0.5
        self.pop("LC").ext += strength * SHOCK_LC
        self.pop("LHb").ext += strength * SHOCK_LHB

    def stop_signal(self, strength=None):
        strength = STOP_STRENGTH if strength is None else strength
        if AUD_STOP_ON:
            # the stop signal is a tone: it has to be heard first
            self.pop("MGN").ext += strength * self._g("MGN")
        else:
            self.pop("rIFG").ext += strength

    def pain(self, strength=6.0):
        """Own pain for this step: drives the nociceptive thalamus."""
        self.pop("TH_noc").ext += strength

    def see_face(self, k, strength=6.0):
        """A face for this step (0 = showing pain, 1 = neutral): drives one
        STS channel. Face perception itself is not modelled."""
        self.pop(f"STS_{k}").ext += strength

    def motor_rates(self):
        return np.array([self.pop(f"M1_{a}").rate.mean() for a in range(N_ACT)])

    def dopamine_rate(self):
        return float(self.net.da_level)

    def freezing(self):
        """Fear readout: central amygdala output (drives PAG freezing)."""
        return float(self.pop("CeA").rate.mean())

    def step(self, ms=1):
        for _ in range(ms):
            self.net.step()


def _chain_masks(n_per, n_bins):
    return [np.arange(b * n_per, (b + 1) * n_per) for b in range(n_bins)]


def _balance_channels(sk):
    """Move each action channel's tonic input so the channels rest at the same
    rate (KARARLAR #106). Measured with learning off, before the task."""
    net = sk.net
    was, net.plasticity = net.plasticity, False
    # The rounds advance the network, which would shift every task's starting
    # point and so move findings that have nothing to do with the action
    # channels. So the random streams are put back where they were and the
    # network is reset afterwards; only the tonic inputs keep their new values.
    arrs = ("v", "u", "g", "buf", "spikes", "ext", "trace", "ca", "rate", "refr",
            "elig", "_noise_buf", "bias")
    keep = {k: getattr(net, k).copy() for k in arrs}
    keep_n = {k: v.bit_generator.state for k, v in net._noise_rng.items()}
    keep_r = net.rng.bit_generator.state
    keep_t, keep_i = net.t, net._noise_i
    keep_h = list(net._pre_hist)
    keep_m = {k: (m.level, m.level_dip, m.baseline) for k, m in net.modulators.items()}
    for _ in range(CHAN_HOMEO):
        rates = {}
        acc = {f"{nm}_{a}": 0.0 for nm in CHAN_HOMEO_POPS for a in range(N_ACT)}
        for _t in range(CHAN_HOMEO_MS):
            net.step()
            for k in acc:
                acc[k] += net.pops[k].spikes.mean() * 1000.0 / CHAN_HOMEO_MS
        for nm in CHAN_HOMEO_POPS:
            rates[nm] = [acc[f"{nm}_{a}"] for a in range(N_ACT)]
            target = float(np.mean(rates[nm]))
            for a in range(N_ACT):
                p = net.pops[f"{nm}_{a}"]
                d = CHAN_HOMEO_GAIN * (target - rates[nm][a])
                p.bias += d
                net.bias[p.sl] += d      # the built network reads its own copy
    shift = net.bias - keep["bias"]          # all that the rounds leave behind
    for k, v in keep.items():
        getattr(net, k)[...] = v
    net.bias += shift
    for k, st in keep_n.items():
        net._noise_rng[k].bit_generator.state = st
    net.rng.bit_generator.state = keep_r
    net.t, net._noise_i = keep_t, keep_i
    net._pre_hist = keep_h
    for k, (lv, ld, bs) in keep_m.items():
        m = net.modulators[k]
        m.level, m.level_dip, m.baseline = lv, ld, bs
    net.plasticity = was


def build_skeleton(seed=0, scale=1.0, da_gain=1.0, lesion=(), lr_dorsal=1e-5,
                   lr_value=3e-5, lr_fear=4e-6, lr_expect=None, overrides=None,
                   evre="yetiskin", cinsiyet=None, tipik=False, empati=None,
                   vicdan=None, vicdan_5ht=None) -> Skeleton:
    """Build the whole-brain skeleton. ``overrides`` maps a projection name
    ("pre->post") to keyword changes, for drugs, lesions and tuning."""
    if lr_expect is None:
        lr_expect = EXP_LR
    net = Network(seed=seed, fan_scale=scale)
    w_5ht = VICDAN_5HT_LR if vicdan_5ht is None else vicdan_5ht
    table = _pop_table(scale, vicdan)
    for name, (region, n, cell, bias, noise) in table.items():
        net.add(Population(name, n, cell, bias=bias, noise=noise, region=region))
    ov = overrides or {}

    from .evreler import EVRELER, uygula, evre_al
    from . import cinsiyet as CS
    from ..veri import atlas as ATL
    # a measured subject of a sex is one person drawn from that group's
    # distribution (KARARLAR #87); tipik=True gives the group's mean person
    cs = (CS.CINSIYETLER[cinsiyet] if tipik else CS.birey(cinsiyet, seed)) if cinsiyet else None
    ev = CS.evre_icin(evre, cs) if cs is not None else evre_al(evre)

    def C(pre, post, **kw):
        kw = uygula(ev, pre, post, kw)   # life stage (H3); adult = unchanged
        if cs is not None:
            kw = CS.uygula(cs, pre, post, kw)   # sex (H4); None = unchanged
        if ATLAS_W:
            kw = ATL.uygula(pre, post, kw, ATLAS_W)   # 0 = unchanged
        kw.update(ov.get(f"{pre}->{post}", {}))
        if kw.pop("off", False):
            return None
        return net.connect(pre, post, **kw)

    # Each cue's own share of the basolateral amygdala (KARARLAR #114): with
    # FEAR_PER_CUE the sensory links reach only that share, so learning that one
    # tone is safe cannot lower the fear of the others. Off: no post_sel, wiring
    # identical.
    bla_pay = (np.array_split(np.arange(net.pops["BLA"].n), N_STIM)
               if FEAR_PER_CUE else [None] * N_STIM)
    # The central amygdala is split the same way. A cue's share of the
    # basolateral amygdala is a quarter of its cells, so a shared central
    # amygdala that samples every cell alike receives only a quarter of the
    # drive and, under its steady interneuron inhibition, stays below threshold
    # (measured: basolateral 2.8 -> 9.1 Hz while central fell 2.4 -> 0.5). The
    # central nucleus has cue-selective cells of its own (Ciocchi 2010;
    # Haubensak 2010; Yu 2017), so each share takes its own, with the pair
    # probability multiplied by the number of cues to keep the number of
    # synapses each cell receives the same as before.
    cea_pay = (np.array_split(np.arange(net.pops["CeA"].n), N_STIM)
               if FEAR_PER_CUE else [None] * N_STIM)

    # --- sensory thalamus -> sensory cortex (topographic per stimulus) ---
    for k in range(N_STIM):
        C(f"TH_sens_{k}", f"CTX_sens_{k}", p=0.3, w=0.25, delay=3,
          reference="LGN/MGN -> katman 4 (Sherman & Guillery 2006)")
        C(f"TH_sens_{k}", "CTX_sens_FS", p=0.2, w=0.03, delay=3,
          reference="talamokortikal ileri besleme inhibisyonu (Gabernet 2005)")
        C("CTX_sens_FS", f"CTX_sens_{k}", p=0.3, w=0.06, syn="gaba_a", delay=1,
          reference="yerel PV inhibisyonu")
        C(f"CTX_sens_{k}", "CTX_sens_FS", p=0.2, w=0.03, delay=1, reference="yerel")
        C(f"CTX_sens_{k}", f"TH_sens_{k}", p=0.1, w=0.01, delay=6,
          reference="katman 6 kortikotalamik geri bildirim")
        C(f"CTX_sens_{k}", "PFC", p=0.06, w=0.05, delay=5,
          reference="duyu -> asosiyasyon -> prefrontal (Felleman & Van Essen 1991)")
        C(f"CTX_sens_{k}", "BLA", p=0.1, w=0.01, delay=8, plastic="d1", modulator="ne",
          lr=lr_fear, w_max=FEAR_W_MAX, elig_rule="pre", tau_elig=300.0, post_sel=bla_pay[k],
          reference="duyu korteksi -> lateral amigdala; şokla gelen noradrenalin öğrenmeyi açar "
                    "(LeDoux 2000; Johansen 2014)")
        C(f"TH_sens_{k}", "BLA", p=0.1, w=0.01, delay=4, plastic="d1", modulator="ne",
          lr=lr_fear, w_max=FEAR_W_MAX, elig_rule="pre", tau_elig=300.0, post_sel=bla_pay[k],
          reference="talamus -> lateral amigdala, kısa yol (LeDoux 2000; Johansen 2014)")
        if FEAR_LHB_ON:
            C(f"CTX_sens_{k}", "LHb", p=0.15, w=FEAR_LHB_W0, delay=6, plastic="d1",
              modulator="ne", elig_rule="pre", lr=FEAR_LHB_LR, w_max=FEAR_LHB_WMAX,
              soft_bounds=True, relax_tau=EXT_RELAX,
              reference="şoku haber veren ses -> lateral habenula; uyarı ipucu dopamini "
                        "durdurur (Mirenowicz & Schultz 1996; Matsumoto & Hikosaka 2009)")
        C(f"CTX_sens_{k}", "CB_GrC", p=0.03, w=0.04, delay=6,
          reference="korteks -> pons -> yosunsu lif -> granül (Schmahmann 1997)")
        for a in range(N_ACT):
            C(f"CTX_sens_{k}", f"STR_D1_{a}", p=0.25, w=STR_CTX_W, delay=4, nmda_ratio=0.3,
              plastic="d1", lr=lr_dorsal, relax_tau=RELAX_MS, elig_rule=STR_ELIG, tau_elig=STR_TAU_ELIG, soft_bounds=STR_SOFT,
              modulator="da_eylem" if DA_DEADZONE_ACT > 0 else "da",
              reference="kortikostriatal, D1 MSN; dopaminle STDP (Shen 2008; Reynolds 2001)")
            C(f"CTX_sens_{k}", f"STR_D2_{a}", p=0.25, w=STR_CTX_W, delay=4, nmda_ratio=0.3,
              plastic="d2", lr=lr_dorsal, relax_tau=RELAX_MS, elig_rule=STR_ELIG, tau_elig=STR_TAU_ELIG, soft_bounds=STR_SOFT,
              modulator="da_eylem" if DA_DEADZONE_ACT > 0 else "da",
              reference="kortikostriatal, D2 MSN; dopamin LTD/LTP tersi (Shen 2008)")
        C(f"CTX_sens_{k}", "STR_FSI", p=0.1, w=0.03, delay=4,
          reference="korteks -> striatal FSI (Mallet 2005)")

    # --- prefrontal ---
    C("PFC", "PFC", p=0.03, w=0.02, delay=2, nmda_ratio=0.5,
      reference="yinelemeli katman 2/3 bağlantıları")
    C("PFC", "PFC_FS", p=0.1, w=0.03, delay=1, reference="yerel")
    C("PFC_FS", "PFC", p=0.3, w=0.06, syn="gaba_a", delay=1, reference="yerel PV")
    C("PFC", "VS", p=0.05, w=0.01, delay=4, reference="mPFC/OFC -> akumbens (Haber 2003)")
    C("PFC", "rIFG", p=0.05, w=0.02, delay=3, reference="prefrontal içi")
    C("PFC", "BLA", p=0.03, w=0.02, delay=6, reference="mPFC -> BLA")
    C("PFC", "LC", p=0.02, w=0.02, delay=8, reference="mPFC/ACC -> LC (Aston-Jones & Cohen 2005)")
    C("PFC", "DRN", p=0.02, w=0.02, delay=8, reference="mPFC -> DRN (Warden 2012)")
    for a in range(N_ACT):
        C("PFC", f"STR_D1_{a}", p=0.05, w=0.02, delay=4, reference="PFC -> kaudat")
        C("PFC", f"STR_D2_{a}", p=0.05, w=0.02, delay=4, reference="PFC -> kaudat")
        C("PFC", f"M1_{a}", p=0.03, w=0.02, delay=4, reference="premotor -> M1")

    # --- right inferior frontal -> STN (hyperdirect stop pathway) ---
    for a in range(N_ACT):
        C("rIFG", f"STN_{a}", p=0.3, w=STOP_W, delay=4,
          reference="sağ IFG -> STN, hiperdirekt yol (Aron & Poldrack 2006)")

    # --- basal ganglia, one channel per action ---
    for a in range(N_ACT):
        C(f"STR_D1_{a}", f"GPi_{a}", p=0.3, w=0.12, syn="gaba_a", delay=4,
          reference="doğrudan yol D1 -> GPi/SNr (Albin 1989; Gerfen 1990)")
        C(f"STR_D2_{a}", f"GPe_{a}", p=0.3, w=0.12, syn="gaba_a", delay=4,
          reference="dolaylı yol D2 -> GPe")
        C(f"GPe_{a}", f"STN_{a}", p=0.3, w=0.05, syn="gaba_a", delay=3, reference="GPe -> STN")
        C(f"GPe_{a}", f"GPi_{a}", p=0.2, w=0.03, syn="gaba_a", delay=3, reference="GPe -> GPi")
        C(f"STN_{a}", f"GPe_{a}", p=0.2, w=0.02, delay=2, reference="STN -> GPe")
        for b in range(N_ACT):
            C(f"STN_{a}", f"GPi_{b}", p=0.3, w=0.035, delay=2,
              reference="STN -> GPi, yaygın (Parent & Hazrati 1995; Mink 1996)")
        C(f"GPi_{a}", f"TH_mot_{a}", p=0.4, w=0.10, syn="gaba_a", delay=3,
          reference="GPi -> VA/VL talamus (Alexander, DeLong & Strick 1986)")
        C(f"TH_mot_{a}", f"M1_{a}", p=0.3, w=0.10, delay=3, reference="VA/VL -> motor korteks")
        C(f"M1_{a}", f"TH_mot_{a}", p=0.2, w=0.012, delay=4, reference="M1 -> talamus geri bildirim")
        C(f"M1_{a}", f"M1_{a}", p=0.1, w=0.012, delay=2, reference="yerel yineleme")
        C(f"M1_{a}", "M1_FS", p=0.2, w=0.04, delay=1, reference="yerel")
        C("M1_FS", f"M1_{a}", p=0.4, w=0.08, syn="gaba_a", delay=1, reference="yerel PV, kanallar arası rekabet")
        C(f"M1_{a}", f"STR_D1_{a}", p=0.2, w=0.03 * EFF_GAIN, delay=4,
          reference="M1 -> putamen, somatotopik; hareket kopyası (Alexander 1986; Kincaid 1998)")
        C(f"M1_{a}", f"STR_D2_{a}", p=0.2, w=0.03 * EFF_GAIN, delay=4, reference="M1 -> putamen (D2 MSN'lere de)")
        C(f"TH_mot_{a}", "M1_FS", p=0.2, w=0.03, delay=3, reference="talamus -> korteks ileri besleme inhibisyonu")
        C(f"TH_mot_{a}", f"STR_D1_{a}", p=0.2, w=0.02 * EFF_GAIN, delay=3,
          reference="talamostriatal (CM/Pf -> striatum; Smith 2004)")
        C(f"TH_mot_{a}", f"STR_D2_{a}", p=0.2, w=0.02 * EFF_GAIN, delay=3, reference="talamostriatal")
        C(f"M1_{a}", f"STN_{a}", p=0.1, w=0.02, delay=3, reference="M1 -> STN")
        C(f"M1_{a}", "CB_GrC", p=0.03, w=0.03, delay=6, reference="korteks -> pons -> beyincik")
        C("STR_FSI", f"STR_D1_{a}", p=0.3, w=0.05, syn="gaba_a", delay=1, reference="FSI -> MSN (Koós & Tepper 1999)")
        C("STR_FSI", f"STR_D2_{a}", p=0.3, w=0.05, syn="gaba_a", delay=1, reference="FSI -> MSN")
        for b in range(N_ACT):
            if a != b:
                C(f"STR_D1_{a}", f"STR_D1_{b}", p=0.1, w=0.02, syn="gaba_a", delay=1,
                  reference="MSN yan inhibisyonu (Tunstall 2002)")
        C(f"CB_DCN", f"TH_mot_{a}", p=0.1, w=0.02, delay=4, reference="derin çekirdekler -> VL talamus")
        C(f"PPN", f"TH_mot_{a}", p=0.05, w=0.01, delay=4, reference="PPN -> talamus")
        C(f"GPi_{a}", "PPN", p=0.05, w=0.02, syn="gaba_a", delay=4, reference="GPi -> PPN")

    # --- hippocampal time cells (cue-specific sequences) ---
    chains = {}
    for k in range(N_STIM):
        pk = net.pops[f"HPC_time_{k}"]
        n_per = pk.n // N_BINS
        masks = _chain_masks(n_per, N_BINS)
        chains[k] = masks
        topo = np.zeros((pk.n, pk.n), dtype=bool)
        for b in range(N_BINS - 1):
            topo[np.ix_(masks[b + 1], masks[b])] = True
        C(f"HPC_time_{k}", f"HPC_time_{k}", p=1.0, w=0.09, delay=BIN_MS, topographic=topo,
          reference="hipokampal zaman hücreleri dizisi (MacDonald ve ark. 2011)")
        C(f"CTX_sens_{k}", "HPC_CA3", p=0.03, w=0.03, delay=8, reference="korteks -> entorinal -> CA3")
        C(f"HPC_time_{k}", "VS", p=0.15, w=0.008, delay=4, nmda_ratio=0.3, plastic="d1", lr=lr_value, w_max=0.025,
          elig_rule="pre", tau_elig=300.0,
          reference="ventral hipokampus -> akumbens; dopaminle öğrenme (Britt 2012); "
                    "basitleştirme: uygunluk izi yalnız presinaptik etkinlikten (Frémaux 2013 TD kuralı)")
        C(f"HPC_time_{k}", "BLA", p=0.02, w=0.02, delay=6, reference="ventral CA1 -> BLA")
        if EXT_ON and REL_ON and EXT_REL_MOD:
            C(f"HPC_time_{k}", "IL", p=0.3, w=0.0, delay=6,
              pre_sel=np.concatenate([masks[b] for b in range(*EXT_VETO_BINS)]),
              plastic="d1", elig_rule="pre", modulator="rahatlama", lr=EXT_REL_LR,
              w_max=EXT_WMAX, soft_bounds=True, relax_tau=EXT_RELAX,
              name=f"HPC_time_{k}_rahat->IL",
              reference="şokun beklendiği andaki zaman hücreleri -> IL; rahatlama hücreleri "
                        "ateşlediğinde güçlenir (Milad & Quirk 2002; Salinas-Hernandez 2018)")
        if EXT_ON and EXT_VETO_ON:
            _late = np.concatenate([masks[b] for b in range(*EXT_VETO_BINS)])
            C(f"HPC_time_{k}", "IL", p=0.3, w=EXT_VETO_W, delay=6, pre_sel=_late,
              plastic="d1", elig_rule="pre", modulator="da_sonme", lr=EXT_VETO_LR,
              w_max=EXT_WMAX, soft_bounds=True, relax_tau=EXT_RELAX,
              name=f"HPC_time_{k}_gec->IL",
              reference="şokun beklediği andaki zaman hücreleri -> IL; şok gelmezse "
                        "güçlenir, gelirse dopamin çöküşü iptal eder (Milad & Quirk 2002)")
        if REL_ON:
            C(f"HPC_time_{k}", "Rahatlama", p=0.3, w=REL_TIME_W, delay=4,
              pre_sel=np.concatenate([masks[b] for b in range(*EXT_VETO_BINS)]),
              name=f"HPC_time_{k}_gec->Rahatlama",
              reference="şokun beklendiği andaki zaman hücreleri -> rahatlama hücreleri")
        C(f"HPC_time_{k}", "VTA_GABA", p=0.15, w=EXP_W0, delay=EXP_DELAY, plastic="d1", lr=lr_expect,
          w_max=EXP_WMAX, elig_rule=EXP_RULE, tau_elig=EXP_TAU_ELIG, soft_bounds=True,
          reference="ödül beklentisi: VTA GABA hücreleri beklenen ödül anında ateşleyip dopamin "
                    "patlamasını çıkarır (Cohen 2012; Eshel 2015); girdi burada zaman hücrelerinden")
    C("HPC_CA3", "HPC_CA3", p=0.05, w=0.02, delay=3, reference="CA3 yinelemeli")
    C("HPC_CA3", "VS", p=0.03, w=0.008, delay=5, reference="hipokampus -> akumbens")
    C("HPC_CA3", "PFC", p=0.02, w=0.02, delay=6, reference="hipokampus -> mPFC")
    C("BF", "HPC_CA3", p=0.05, w=0.01, delay=5, reference="medial septum -> hipokampus")

    # --- value -> dopamine: TD-like difference via fast and slow routes ---
    C("VS", "VP", p=0.3, w=0.10, syn="gaba_a", delay=3,
      reference="akumbens -> ventral pallidum (Zahm 1989)")
    C("VP", "VTA_DA", p=0.3, w=0.035, syn="gaba_a", delay=2,
      reference="ventral pallidum -> VTA, tonik inhibisyon (Floresco 2003)")
    C("VS", "VTA_DA", p=0.3, w=0.0045, syn="gaba_b", delay=60,
      reference="striozomal MSN -> dopamin nöronu, yavaş GABA-B; 60 ms gecikme GABA-B yanıtının yavaş yükselişini temsil eder (Fujiyama 2011; Joel, Niv & Ruppin 2002)")
    C("LH", "VTA_DA", p=0.3, w=LH_DA_W, delay=3,
      reference="lateral hipotalamus -> VTA, ödül (Nieh 2016)")
    C("PPN", "VTA_DA", p=0.1, w=0.02, delay=3, reference="PPN -> VTA (Okada 2009)")
    # --- negative prediction error: lateral habenula -> RMTg -> dopamine ---
    # LHb fires more when an expected reward is omitted (Matsumoto & Hikosaka
    # 2007). Expectation reaches LHb by disinhibition: value in VS silences
    # VP and lifts VP's tonic inhibition of LHb. The route is slower than the
    # direct VP -> VTA route, so dopamine follows the change in value (the
    # TD difference V(t+1) - V(t)) and an expected reward is partly cancelled.
    if HB_VP_LHB:
      C("VP", "LHb", p=0.3, w=LHB_VP_W, syn="gaba_a", delay=LHB_DELAY,
      reference="ventral pallidum -> lateral habenula (Knowland 2017; Faget 2018); gecikme: iki ek sinaps ve habenula entegrasyonu")
    if HB_EP_ON:
        # Habenula-projecting pallidal neurons (entopeduncular nucleus in
        # rodents, GPb/GPh in primates) fire at the time an expected reward
        # should come and are silenced by reward; they excite LHb, so LHb
        # bursts when an expected reward is omitted and pauses when reward
        # comes (Hong & Hikosaka 2008; Stephenson-Jones 2016). Expectation is
        # learned from hippocampal time cells with the same rule and values
        # as the VTA GABA expectation (no new tuned value).
        for k in range(N_STIM if HB_EP_EXPECT else 0):
            C(f"HPC_time_{k}", "EP_hb", p=0.15, w=EXP_W0, delay=EXP_DELAY, plastic="d1", lr=lr_expect,
              w_max=EXP_WMAX, elig_rule=EXP_RULE, tau_elig=EXP_TAU_ELIG, soft_bounds=True,
              reference="beklenen ödül anı -> habenulaya yansıyan pallidum (Stephenson-Jones 2016; Hong & Hikosaka 2008); "
                        "öğrenme kuralı VTA GABA beklentisiyle aynı")
        if HB_VS_EP_W > 0:
            C("VS", "EP_hb", p=0.3, w=HB_VS_EP_W, syn="gaba_a", delay=3,
              reference="striozom / ventral striatum -> habenulaya yansıyan pallidum, GABA (Rajakumar 1993; "
                        "Stephenson-Jones 2016); ödül ipucu EP'yi susturur (Hong & Hikosaka 2008)")
        C("LH", "EP_hb", p=0.3, w=HB_LH_EP_W, syn=HB_LH_EP_SYN, delay=3,
          reference="ödül EP/GPh habenula hücrelerini susturur (Hong & Hikosaka 2008; Stephenson-Jones 2016); "
                    "basitleştirme: ödül sinyali burada LH'den")
        C("EP_hb", "LHb", p=0.3, w=HB_EP_W, delay=3,
          reference="EP/GPh -> lateral habenula, uyarıcı (Shabel 2012; Hong & Hikosaka 2008)")
    C("LHb", "RMTg", p=0.3, w=0.05, delay=3,
      reference="lateral habenula -> RMTg (Jhou 2009; Hong 2011)")
    if REL_ON:
        if REL_LHB_W > 0.0:
            C("LHb", "Rahatlama", p=0.3, w=REL_LHB_W, delay=3,
              reference="lateral habenula -> rahatlama hücreleri: yalnız şok beklenirken açılsın")
        C("RMTg", "Rahatlama", p=0.3, w=REL_RMTG_W, syn="gaba_a", delay=2,
          reference="RMTg -| rahatlama hücreleri: şokun GABA patlaması onları susturur")
        C("Rahatlama", "VTA_DA", p=0.3, w=REL_DA_W, delay=2,
          reference="rahatlama hücreleri -> dopamin: beklenen şok gelmeyince patlama "
                    "(Salinas-Hernandez 2018)")
    C("RMTg", "VTA_DA", p=0.3, w=LHB_RMTG_W, syn="gaba_a", delay=2,
      reference="RMTg -> dopamin nöronları, güçlü GABA (Jhou 2009; Bourdy & Barrot 2012)")
    C("VTA_GABA", "VTA_DA", p=0.3, w=0.2, syn="gaba_a", delay=1,
      reference="VTA GABA -> DA, beklentiyi ödül tepkisinden çıkarır (Eshel 2015)")
    C("LH", "VTA_GABA", p=0.1, w=0.005, delay=3, reference="LH -> VTA GABA (zayıf)")
    C("CeA", "VTA_DA", p=0.05, w=0.01, syn="gaba_a", delay=4, reference="CeA -> VTA")
    C("VTA_DA", "PFC", p=0.05, w=0.005, delay=10, reference="mezokortikal dopamin (iletim)")
    C("DRN", "VTA_DA", p=0.05, w=0.01, delay=5, reference="DRN -> VTA")

    # --- amygdala, hypothalamus, brainstem ---
    if FEAR_PER_CUE:
        for _k in range(N_STIM):
            C("BLA", "CeA", p=0.2 * N_STIM, w=0.05, delay=3,
              pre_sel=bla_pay[_k], post_sel=cea_pay[_k], name=f"BLA_pay_{_k}->CeA_pay_{_k}",
              reference="BLA -> CeA, ipucuna özgü hat (Pare 2004; Ciocchi 2010)")
    else:
        C("BLA", "CeA", p=0.2, w=0.05, delay=3, reference="BLA -> CeA (Pare 2004)")
    C("BLA", "VS", p=0.05, w=0.01, delay=4, reference="BLA -> akumbens (Ambroggi 2008)")
    C("BLA", "PFC", p=0.02, w=0.02, delay=6, reference="BLA -> mPFC")
    C("CeA", "LC", p=0.2, w=0.04, syn="ampa", delay=5, reference="CeA -> LC, CRF (Valentino 2008)")
    if FRUST_ON:
        C("LHb", "PBN", p=0.2, w=FRUST_LHB_PBN_W, delay=4,
          dep_u=FRUST_PBN_DEP_U, dep_tau=FRUST_PBN_DEP_TAU,
          reference="lateral habenula -> parabrakiyal çekirdek (Herkenham ve Nauta 1979)")
        C("PBN", "CeA", p=0.2, w=FRUST_PBN_CEA_W, delay=4,
          reference="parabrakiyal -> merkezi amigdala (Bernard ve Besson 1990; Han 2015, CGRP)")
    C("CeA", "PVN", p=0.2, w=0.04, delay=5, reference="CeA -> BNST -> PVN (Herman 2005)")
    C("CeA", "PPN", p=0.05, w=0.02, syn="gaba_a", delay=4, reference="CeA -> beyin sapı")
    C("LC", "PFC", p=0.05, w=0.005, delay=10, reference="LC -> korteks (iletim)")
    C("BF", "PFC", p=0.05, w=0.005, delay=6, reference="bazal önbeyin -> korteks")
    C("DRN", "PFC", p=0.03, w=0.005, delay=8, reference="raphe -> korteks")
    C("PFC", "BF", p=0.02, w=0.02, delay=6, reference="PFC -> bazal önbeyin")

    # --- cerebellum ---
    C("CB_GrC", "CB_PC", p=0.3, w=0.01, delay=2, reference="paralel lifler -> Purkinje")
    C("IO", "CB_PC", p=0.3, w=0.3, delay=2, reference="tırmanıcı lif -> Purkinje (Ito 2001)")
    C("CB_PC", "CB_DCN", p=0.4, w=0.06, syn="gaba_a", delay=2, reference="Purkinje -> derin çekirdekler")
    C("CB_DCN", "IO", p=0.2, w=0.03, syn="gaba_a", delay=4, reference="DCN -> alt zeytin (nükleoolivar)")

    # --- stopping: pause (STN) then cancel (arkypallidal GPe -> striatum) ---
    if AUD_STOP_ON:
        C("MGN", "A1", p=0.3, w=0.25, delay=3, reference="MGN -> A1 (işitsel röle)")
        C("A1", "rIFG", p=0.2, w=AUD_IFG_W, delay=5,
          reference="işitsel korteks -> ventral dikkat ağı / sağ IFG (Aron 2014; Corbetta 2008)")
    if ARKY_ON:
        for a in range(N_ACT):
            C(f"STN_{a}", "GPe_A", p=0.3, w=ARKY_IN_W, delay=2,
              reference="STN -> GPe; arkipallidal hücreler dur sinyaline yanıt verir (Mallet 2016)")
            C("GPe_A", f"STR_D1_{a}", p=0.3, w=ARKY_OUT_W, syn="gaba_a", delay=3,
              reference="arkipallidal GPe -> striatum: başlamış 'git' sürecini iptal eder (Mallet 2016; Schmidt 2013)")
            C("GPe_A", f"STR_D2_{a}", p=0.3, w=ARKY_OUT_W, syn="gaba_a", delay=3,
              reference="arkipallidal GPe -> striatum (Mallet 2016)")

    # --- fear extinction: tone -> infralimbic -> intercalated cells -| CeA ---
    if EXT_ON:
        C("BLA", "IL", p=0.2, w=BLA_IL_W, delay=6,
          reference="BLA -> infralimbik korteks (Senn 2014; Likhtik 2005)")
        for k in range(N_STIM):
            da_rule = EXT_RULE == "da"
            C(f"CTX_sens_{k}", "IL", p=0.15, w=EXT_W0, delay=6, plastic="d1" if da_rule else "hebb",
              elig_rule=EXT_ELIG if da_rule else "coinc",
              modulator="da",
              lr=EXT_LR_DA if da_rule else EXT_LR, w_max=EXT_WMAX, soft_bounds=True,
              ca_thresh=EXT_CA_THRESH, relax_tau=EXT_RELAX, pre_thresh=EXT_PRE_CA,
              reference="ses -> IL; sönme sırasında IL'de ateşlemeyle birlikte güçlenir "
                        "(Milad & Quirk 2002; Burgos-Robles 2007)")
        if EXT_NEURONS:
            for k in range(N_STIM):
                _ext = f"BLA_ext_{k}" if EXTN_PER_CUE else "BLA_ext"
                C(f"CTX_sens_{k}", _ext, p=0.15, w=EXTN_W0, delay=6, plastic="d1",
                  elig_rule="pre", modulator=("rahatlama" if EXTN_REL_MOD else "da"),
                  lr=EXTN_LR, w_max=EXTN_WMAX, pre_thresh=EXTN_PRE_CA,
                  soft_bounds=True, tau_elig=EXTN_TAU_ELIG, relax_tau=EXT_RELAX,
                  reference="ses -> sönme hücreleri; şok gelmeyince gelen rahatlama "
                            "dopaminiyle güçlenir (Herry 2008; Salinas-Hernández 2018)")
            for _ext in ([f"BLA_ext_{k}" for k in range(N_STIM)] if EXTN_PER_CUE else ["BLA_ext"]):
                C("IL", _ext, p=0.3, w=EXTN_IL_W, delay=4,
                  reference="infralimbik korteks -> sönme hücreleri (Senn 2014; Herry 2008)")
                C(_ext, "ITC", p=0.3, w=EXTN_ITC_W, delay=3,
                  reference="sönme hücreleri -> ITC (Herry 2008; Amano 2010)")
            if FEAR_PER_CUE:
                # the cue's own extinction cells silence the cue's own fear cells
                # through local interneurons, instead of the shared ITC
                for k in range(N_STIM):
                    C(f"BLA_ext_{k}", f"BLA_FS_{k}", p=0.3, w=FEAR_FS_W, delay=2,
                      reference="sönme hücreleri -> yerel ara nöronlar (Herry 2008; Trouche 2013)")
                    C(f"BLA_FS_{k}", "BLA", p=0.3, w=FEAR_FS_BLA_W, syn="gaba_a", delay=1,
                      post_sel=bla_pay[k], name=f"BLA_FS_{k}->BLA_pay_{k}",
                      reference="yerel ara nöronlar -| o ipucunun korku hücreleri "
                                "(Amano 2010 ITC yolunun bazolateral içi karşılığı)")
        C("IL", "ITC", p=0.3, w=IL_ITC_W, delay=4, reference="IL -> amigdala ara hücreleri (Pinard 2012)")
        C("ITC", "CeA", p=0.3, w=ITC_CEA_W, syn="gaba_a", delay=2,
          reference="ITC -> merkezi amigdala inhibisyonu (Pare 2004; Amano 2010)")

    if EMP_ON:   # empathy for pain (KARARLAR #105)
        tr = EMPATI if empati is None else empati
        C("TH_noc", "S1", p=0.3, w=EMP_NOC_S1_W, delay=3, reference="VPL -> S1: ağrının yeri ve şiddeti (Apkarian 2005)")
        C("TH_noc", "AI", p=0.2, w=EMP_NOC_AFF_W, delay=5,
          reference="VMpo -> arka insula -> ön insula: ağrının duygusal yanı (Craig 2002); tek bağlantıya indirildi")
        C("TH_noc", "ACC", p=0.2, w=EMP_NOC_AFF_W, delay=5, reference="MD talamus -> ön singulat (Vogt 2005)")
        C("S1", "AI", p=0.1, w=0.05, delay=3, reference="somatosensoriyel korteks -> insula (Augustine 1996)")
        C("AI", "ACC", p=0.1, w=0.05, delay=3, reference="ön insula <-> ön singulat, belirginlik ağı (Seeley 2007)")
        C("ACC", "AI", p=0.1, w=0.05, delay=3, reference="ön insula <-> ön singulat, belirginlik ağı (Seeley 2007)")
        for loc in ("AI", "ACC"):
            C(loc, f"{loc}_FS", p=0.2, w=0.03, delay=1)
            C(f"{loc}_FS", loc, p=0.3, w=0.06, syn="gaba_a", delay=1)
            for k in range(EMP_FACES):
                C(f"STS_{k}", loc, p=0.3, w=EMP_W0, delay=4, plastic="hebb", elig_rule="coinc",
                  lr=EMP_LR * tr, w_max=EMP_W0 + (EMP_WMAX - EMP_W0) * tr, soft_bounds=True,
                  ca_thresh=EMP_CA_THRESH, tau_elig=30.0,
                  reference="STS -> insula / singulat (Allison 2000; Keysers & Gazzola 2014); başkasının ağrısını "
                            "görmek kendi ağrısıyla birlikte yaşandıkça güçlenir")
        w_vic = EMP_LHB_W if vicdan is None else vicdan
        if w_vic > 0:
            C("ACC", "LHb", p=0.2, w=w_vic, delay=4,
              reference="mPFC / ACC -> lateral habenula (Kim ve Lee 2012; Vertes 2004); zarar görmekten kaçınma "
                        "ACC'ye bağlı (Hernandez-Lallement 2020)")

    if w_5ht > 0:
        # Habenula bursts reach the serotonin cells of the dorsal raphe, and
        # serotonin weakens the "go" synapse of the arm that was just chosen
        # (plastic="d2" inverts the modulator's sign on a D1 target). The
        # synapses are a second, parallel set on the same pools, so they need
        # their own name and so their own wiring.
        C("LHb", "DRN", p=0.3, w=DRN_LHB_W, delay=3,
          reference="lateral habenula -> dorsal rafe (Sego 2014; Zhou 2017)")
        for k in range(N_STIM):
            for a in range(N_ACT):
                C(f"CTX_sens_{k}", f"STR_D1_{a}", p=0.25, w=STR_CTX_W, delay=4,
                  nmda_ratio=0.3, name=f"CTX_sens_{k}->STR_D1_{a}:5ht",
                  plastic="d2", lr=w_5ht, relax_tau=RELAX_MS, elig_rule=STR_ELIG,
                  tau_elig=STR_TAU_ELIG, soft_bounds=STR_SOFT, modulator="serotonin",
                  reference="kortikostriatal, D1 MSN, serotoninle öğrenen ikinci küme; "
                            "ceza öğrenmesi serotonine bağlı (Daw 2002; Cools 2008). "
                            "plastic=\"d2\": serotonin yükselince seçilen kolun "
                            "\"git\" sinapsı zayıflasın")

    net.finalize()
    if DA_DEADZONE_ACT > 0:
        net.add_modulator("da_eylem", "VTA_DA", DA_TONIC_HZ, deadzone=DA_DEADZONE_ACT,
                          deadzone_dip=DA_DEADZONE_DIP, tau_dip=DA_TAU_DIP, cap=DA_CAP,
                          dip_gain=DA_DIP_GAIN, tau_level=DA_TAU_LEVEL)
    if EXT_ON and EXT_VETO_ON:
        _mv = net.add_modulator("da_sonme", "VTA_DA", DA_TONIC_HZ, deadzone=1e9, tau_tonic=EXT_VETO_TAU_TONIC,
                                deadzone_dip=EXT_VETO_DIP, tau_dip=EXT_VETO_TAU_DIP,
                                cap=DA_CAP, dip_gain=DA_DIP_GAIN, tau_level=DA_TAU_LEVEL)
        _mv.offset = EXT_VETO_DRIVE
    if REL_ON:
        net.add_modulator("rahatlama", "Rahatlama", REL_TONIC_HZ, deadzone=REL_DEADZONE,
                          cap=DA_CAP, tau_level=DA_TAU_LEVEL)
    net.add_modulator("da", "VTA_DA", DA_TONIC_HZ, deadzone=DA_DEADZONE, deadzone_dip=DA_DEADZONE_DIP, tau_dip=DA_TAU_DIP, cap=DA_CAP,
                      dip_gain=DA_DIP_GAIN, tau_level=DA_TAU_LEVEL)
    # only strong locus coeruleus bursts (as after a shock, not the brief
    # orienting response to any new tone) open amygdala plasticity
    if w_5ht > 0:
        net.add_modulator("serotonin", "DRN", DRN_TONIC_HZ, deadzone=DRN_DEADZONE,
                          tau_level=DRN_TAU_LEVEL)
    net.add_modulator("ne", "LC", NE_TONIC_HZ, deadzone=NE_DEADZONE, tau_level=NE_TAU_LEVEL)
    if FRUST_M1_GAIN:
        # the same nucleus read through a slower filter: noradrenaline acts on
        # the cortex for far longer than it gates a synapse
        net.add_modulator("ne_yavas", "LC", NE_TONIC_HZ, deadzone=FRUST_NE_DEADZONE,
                          tau_level=FRUST_NE_TAU, tau_dip=FRUST_NE_TAU)
        for _a in range(N_ACT):
            net.add_mod_drive("ne_yavas", f"M1_{_a}", FRUST_M1_GAIN)
    if FRUST_D2_GAIN:
        for _a in range(N_ACT):
            net.add_mod_drive("da", f"STR_D2_{_a}", -FRUST_D2_GAIN)
    if FRUST_LC_GAIN:
        net.add_mod_drive("da", "LC", -FRUST_LC_GAIN)
    net.da_gain = da_gain
    net.reset()
    gains = {name: net.stream("gain", name).uniform(1 - INPUT_SPREAD, 1 + INPUT_SPREAD, net.pops[name].n)
             for name in ["LH"] + [f"TH_sens_{k}" for k in range(N_STIM)]}
    sk = Skeleton(net, scale, chains, gains)
    sk.evre, sk.cinsiyet = evre, cinsiyet
    from .evreler import evre_yasi
    sk.yas = evre_yasi(evre)
    if CHAN_HOMEO:
        _balance_channels(sk)
    for name in lesion:
        for pname, p in net.pops.items():
            if pname == name or pname.startswith(name + "_") or p.region == name:
                p.lesioned = True
    return sk
