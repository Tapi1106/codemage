"""Odraz kouzel bossů (D-276): omráčí jen kouzlo vrácené sesílateli, takže řádek s cílem musí mít každé z nich.

Cíl i pojistku, která ho drží na hráči, dokud je v programu chyba z látky oblasti, mají kouzla napsané ve svých
zdrojích. Tahle kontrola jen nepustí do hry kouzlo, které by nešlo odrazit.
"""


def reflectable(spell_id: str, source: str, language: str) -> str:
    caster = "'guardian'" if language == "sql" else "strazce"
    if not spell_id.startswith("p_") and caster not in source:       # Adino cvičné kouzlo se neodráží
        raise ValueError(f"{language} {spell_id}: kouzlo nemá {caster}, nejde odrazit")
    return source
