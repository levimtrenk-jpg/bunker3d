# people of 1967 for "six handshakes" (all CC0 MakeHuman parts).  python3 handshakes/chars67.py NAME OUTDIR
import sys, os; here = os.path.dirname(os.path.abspath(__file__)); H = os.path.join(here, '..', 'humans'); sys.path[:0] = [H, here]
_b = dict(eyebrows='eyebrow001/eyebrow001.mhclo', redness=.2)
P = lambda g, age, mus, wei, pro, hei, ca, af, as_, cup=.5: dict(gender=g, age=age, muscle=mus, weight=wei, proportions=pro, height=hei, cupsize=cup, firmness=.55, race=dict(caucasian=ca, african=af, asian=as_))
S = {
 'hmil': dict(_b, phenotype=P(1.0, .52, .50, .50, .72, .56, .86, .04, .10), skin='middleage_caucasian_male/middleage_caucasian_male.mhmat', hair='short02/short02.mhclo', hair_mode='none', melanin=.90, iris=(.10, .06, .03), stubble=True, clothes=['male_elegantsuit01', 'shoes01'], recolor={}),
 'hgent': dict(_b, phenotype=P(1.0, .80, .42, .72, .60, .50, .95, .0, .05), skin='old_caucasian_male/old_caucasian_male.mhmat', hair='short02/short02.mhclo', hair_mode='none', melanin=.08, iris=(.12, .20, .28), clothes=['male_elegantsuit01', 'shoes04', 'fedora01'], recolor={}),
 'hlady': dict(phenotype=P(0.0, .47, .46, .50, .80, .46, .95, .0, .05), skin='toigo_light_skin_with_natural_makeup/toigo_light_skin_with_natural_makeup.mhmat', hair='toigo_curled_under_bob/toigo_curled_under_bob.mhclo', hair_mode='card', melanin=.30, redness=.35, hair_len=(.03, .09), eyebrows='eyebrow010/eyebrow010.mhclo', iris=(.12, .20, .26), clothes=['female_elegantsuit01', 'toigo_ballet_flats'], recolor={}),
 'hasw': dict(phenotype=P(0.0, .42, .48, .44, .82, .44, .05, .0, .95), skin='young_asian_female/young_asian_female.mhmat', hair='toigo_blunt_bob_with_bangs/toigo_blunt_bob_with_bangs.mhclo', hair_mode='card', melanin=1.0, redness=.1, hair_len=(.03, .09), eyebrows='eyebrow009/eyebrow009.mhclo', iris=(.06, .03, .015), clothes=['female_elegantsuit01', 'toigo_ballet_flats'], recolor={}),
 'hcas': dict(_b, phenotype=P(1.0, .44, .58, .46, .74, .58, .30, .10, .60), skin='young_asian_male/young_asian_male.mhmat', hair='short02/short02.mhclo', hair_mode='none', melanin=.98, iris=(.07, .035, .015), clothes=['male_casualsuit03', 'shoes01'], recolor={}),
}
if __name__ == '__main__':
    import chars; chars.C.update(S); src = open(os.path.join(H, 'hbuild.py')).read().replace('if s.get("hair_mode") == "short":', 'if s.get("hair_mode") == "none": pass\nelif s.get("hair_mode") == "short":').replace('os.path.dirname(os.path.abspath(__file__))', repr(H)); exec(compile(src, 'hbuild.py', 'exec'))
