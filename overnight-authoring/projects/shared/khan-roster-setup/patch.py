"""Apply the Shere-Khan and Solo roster correction to a Spell Parity JASS payload."""
import re

def patch(script, solo):
    assert "set udg_hero_type[71]='O00X'" in script
    for key,old,new in [('STR_base','19','17'),('STR_inc','1.8','2.0'),('AGI_base','20','19'),('AGI_inc','2.4','2.5'),('INT_base','17','14'),('INT_inc','1.7','1.5')]:
        pattern=rf'(?m)^(\s*set udg_hero_{key}\[71\]=){re.escape(old)}(?=\r?$)'
        script,n=re.subn(pattern,lambda m:m[1]+new,script)
        assert n==1,key
    if solo:
        for old,new,count in [
            ("set udg_hero_type[94]='HTf1'","set udg_hero_type[94]=0",1),
            ('set udg_total_hero_count=94','set udg_total_hero_count=93',4),
            (" or id == 'HTf1')",")",1),
            ("if heroType == 'HDk1' or heroType == 'HMu1' or heroType == 'HVg1' then","if heroType == 'HDk1' or heroType == 'HMu1' or heroType == 'HVg1' or heroType == 'HTf1' then",1)]:
            assert script.count(old)==count,old
            script=script.replace(old,new)
    return script
