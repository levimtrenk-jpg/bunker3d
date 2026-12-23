# New people for the dandruff video (all CC0 MakeHuman parts). dman = the hero (black T-shirt), dbath = the same man for the shower.
_hero = dict(gender=1.0, age=0.47, muscle=0.64, weight=0.5, proportions=0.8, height=0.62, cupsize=0.5, firmness=0.5, race=dict(caucasian=0.62, african=0.23, asian=0.15))
_b = dict(eyebrows="eyebrow001/eyebrow001.mhclo", redness=0.2)
D = {
 "dman": dict(_b, phenotype=_hero, skin="toigo_light_skin_male_bronze/toigo_light_skin_male_bronze.mhmat", hair="short02/short02.mhclo", hair_mode="none", melanin=0.93, iris=(0.10, 0.055, 0.025), stubble=True,
              clothes=["elvs_crude_t-shirt_male", "toigo_wool_pants", "shoes05"], recolor={"elvs_crude_t-shirt_male": (0.05, 0.055, 0.07)}),
 "dbath": dict(_b, phenotype=_hero, skin="toigo_light_skin_male_bronze/toigo_light_skin_male_bronze.mhmat", hair="short02/short02.mhclo", hair_mode="none", melanin=0.93, iris=(0.10, 0.055, 0.025), stubble=True,
              clothes=["toigo_wool_pants"], recolor={}),
 "dold": dict(_b, phenotype=dict(gender=1.0, age=0.86, muscle=0.45, weight=0.66, proportions=0.6, height=0.52, cupsize=0.5, firmness=0.4, race=dict(caucasian=0.95, african=0.0, asian=0.05)),
              skin="old_caucasian_male/old_caucasian_male.mhmat", hair="short02/short02.mhclo", hair_mode="none", melanin=0.08, iris=(0.12, 0.2, 0.28),
              clothes=["namuhekam_male_polo_shirt", "toigo_wool_pants", "shoes05"], recolor={"namuhekam_male_polo_shirt": (0.42, 0.07, 0.08)}),
 "dafw": dict(phenotype=dict(gender=0.0, age=0.46, muscle=0.5, weight=0.48, proportions=0.85, height=0.55, cupsize=0.5, firmness=0.6, race=dict(caucasian=0.1, african=0.9, asian=0.0)),
              skin="young_african_female/young_african_female.mhmat", hair="afro01/afro01.mhclo", hair_mode="none", melanin=1.0, redness=0.1, eyebrows="eyebrow009/eyebrow009.mhclo", iris=(0.07, 0.035, 0.015),
              clothes=["joepal_crude_t-shirt_female", "toigo_wool_pants", "shoes06"], recolor={"joepal_crude_t-shirt_female": (0.85, 0.50, 0.08)}),
 "dred": dict(phenotype=dict(gender=0.0, age=0.40, muscle=0.5, weight=0.45, proportions=0.75, height=0.45, cupsize=0.45, firmness=0.6, race=dict(caucasian=1.0, african=0.0, asian=0.0)),
              skin="toigo_light_skin_female_ginger/toigo_light_skin_female_ginger.mhmat", hair="long01/long01.mhclo", hair_mode="card", melanin=0.42, redness=0.95, eyebrows="eyebrow010/eyebrow010.mhclo", iris=(0.12, 0.24, 0.14),
              clothes=["toigo_basic_tucked_t-shirt", "toigo_wool_pants", "shoes06"], recolor={"toigo_basic_tucked_t-shirt": (0.08, 0.32, 0.26)}),
 "dafm": dict(_b, phenotype=dict(gender=1.0, age=0.55, muscle=0.7, weight=0.62, proportions=0.7, height=0.72, cupsize=0.5, firmness=0.5, race=dict(caucasian=0.05, african=0.95, asian=0.0)),
              skin="young_african_male/young_african_male.mhmat", hair="short02/short02.mhclo", hair_mode="none", melanin=1.0, iris=(0.07, 0.035, 0.015), stubble=True,
              clothes=["male_casualsuit02", "shoes05"], recolor={}),
}
