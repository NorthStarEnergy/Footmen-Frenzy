"""Refresh verified tooltip discrepancies on the current 799X test baseline."""
from collections import Counter, defaultdict
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "build/799x-tooltip-review-v4"
TITLE = "799X RC6 Mass Tooltip Review v4"
FILENAME = TITLE + ".w3x"
PREVIOUS = "799X RC6 Mass Archer Regen v2.w3x"
PREVIOUS_SHA = "c3ba1eaf1d01e15eccce6cce15e1fed8859b2b74f5f418e6a1726252c2f734db"
SUPERSEDED = "799X RC6 Mass Tooltip Review v3.w3x"
SUPERSEDED_SHA = "738ed9811f315ba116fc59b7e4ce4bcc502efc5dd8573cac33903a952045cef7"
MAPS = Path.home() / "Documents/Warcraft III/Maps"
ACTIVE = MAPS / "Tests/799X/Shared Balance"
BASE = HERE / "release" / PREVIOUS
OUTPUT = STAGE / "build/799x" / FILENAME
sys.path.insert(0, str(ROOT / "tools"))
from map_archive import Archive, parse_object_data
from restore_rc6_item_text import dump
from wiki.atlas import stock_data
from wiki.map_info import settings
from wiki.map_values import string_table
import build_map

CFG = json.loads((ROOT / "tools.local.json").read_bytes())
spec = importlib.util.spec_from_file_location("mass_checks", HERE.parent / "799x-rc6-mass/restore.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
FN = re.compile(r"(?ms)^function (\w+) takes\b.*?^[ \t]*endfunction")
LITERAL = re.compile(r"""(call BlzSetAbility(?:Research)?(?:Extended)?Tooltip\(')(\w{4})(', )("(?:\\.|[^"\\])*")(, (\d+)\))""")
TOK = re.compile(r"<(\w{4}),([^<>,]+)(,%){0,1}>")
NUMERIC_CLAIMS = {
    label: re.compile(r"(?P<prefix>(?:^|\|n|[|•])\s*(?:\|c[0-9a-fA-F]{8})?"+label+
                      r"(?:\s*\(s\))?\s*:?\s*(?:\|r)?\s*)(?P<number>\d+(?:\.\d+)?)(?!\d|\.\d)(?=s\b|\W|$)",re.I)
    for label in ("Mana","Cooldown","Cast range")
}
CLAIM_FIELDS = {"Mana":"amcs","Cooldown":"acdn","Cast range":"aran"}
for label, pattern in NUMERIC_CLAIMS.items():
    assert pattern.search(f"{label}: 9.5s")["number"] == "9.5"
    assert pattern.search(f"{label}: 9.5 seconds")["number"] == "9.5"
    assert pattern.search(f"{label}: 9s")["number"] == "9"
    assert pattern.search(f"{label}: 9.5.5s") is None
TIP_FIELDS = {
    "units": {b"utip", b"utub"},
    "items": {b"utip", b"utub", b"ides", b"itip", b"iube"},
    "abilities": {b"atp1", b"aub1", b"aret", b"arut", b"aut1", b"auu1"},
    "upgrades": {b"gtp1", b"gub1"},
    "effects": {b"ftip", b"fube"},
}
EXT = dict(units="w3u",items="w3t",abilities="w3a",upgrades="w3q",effects="w3h")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def resolve(text, strings):
    m = re.fullmatch(r"TRIGSTR_(\d+)", text)
    return strings.get(int(m[1]), text) if m else text


def body_slots(jass):
    ff = {m[1]:m[0] for m in FN.finditer(jass)}
    vals = defaultdict(dict)
    for fn in ("Trig_set_spawn_variables_Actions", "Trig_set_base_Actions", "FFGS_InitSettings"):
        for arr, i, value in re.findall(r"(?m)^\s*set ((?:udg|ffgs)_\w+)\[(\d+)\]\s*=\s*([^\n]+)",ff[fn]):
            i = int(i); value = value.strip()
            alias = re.fullmatch(re.escape(arr)+r"\[(\d+)\]",value)
            if alias:
                vals[arr][i] = vals[arr][int(alias[1])]
            elif value.startswith("'"):
                vals[arr][i] = value.strip("'")
            elif re.fullmatch(r"-?\d+(?:\.\d+)?",value):
                vals[arr][i] = float(value) if "." in value else int(value)
    assert set(vals["udg_spawn_unit"])==set(vals["udg_base_type"])==set(vals["ffgs_spawn_interval"])==set(range(51))
    return vals, ff


class Review:
    def __init__(self, archive):
        self.blobs = {}
        self.tables = {}
        self.data = {}
        self.string_blob = archive.read("war3map.wts")
        self.strings = string_table(self.string_blob)
        self.jass = archive.read("war3map.j").decode("utf-8-sig").replace("\r\n","\n")
        self.slots, self.functions = body_slots(self.jass)
        def read(n):
            try:
                return archive.read(n)
            except KeyError:
                return None
        self.stock, self.meta, _, manifest, _ = stock_data(read)
        assert manifest and settings(archive.read("war3map.w3i"))["game_data_set"]==1
        self.game_version = manifest["versions"][0]["version"]
        for group, ext in EXT.items():
            for prefix in ("war3mapSkin", "war3map"):
                name = f"{prefix}.{ext}"
                blob = read(name)
                if blob is None:
                    continue
                extended = ext in ("w3a","w3q")
                parsed = parse_object_data(blob,extended)
                assert dump(parsed)==blob
                self.blobs[name] = blob
                self.tables[name] = (group,extended,parsed)
                for uid,parent,mod in self.walk(parsed):
                    field,kind,raw,_ = mod
                    rank,col = struct.unpack_from("<ii",raw) if extended else (0,0)
                    raw = raw[8:] if extended else raw
                    value = resolve(raw[:-1].decode("utf8"),self.strings) if kind==3 else struct.unpack("<i" if kind==0 else "<f",raw)[0]
                    item = self.data.setdefault((group,uid),{"parent":parent,"fields":{}})
                    if parent != uid:
                        item["parent"] = parent
                    item["fields"][field.decode(),rank,col] = value

    @staticmethod
    def walk(parsed):
        for table in parsed[1]:
            for header, mods in table:
                parent = header[:4].decode("ascii")
                uid = (header[4:8] if header[4:8]!=bytes(4) else header[:4]).decode("ascii")
                for mod in mods:
                    yield uid,parent,mod

    def value(self,group,uid,field,rank=0):
        definitions = self.meta[group].get(field,{})
        data = self.data.get((group,uid),{})
        for (f,r,p), value in data.get("fields",{}).items():
            if (f,r)==(field,rank):
                return value
        column = definitions.get("field","")
        if column.lower()=="data":
            column += chr(64+int(definitions["data"]))
        uid = data.get("parent",uid)
        table = definitions.get("slk","").lower()
        options = self.stock.get((group,uid),{})
        for source,row in reversed(list(options.items())):
            slk = Path(source).stem if source.endswith(".slk") else "profile"
            if slk!=table:
                continue
            values = {k.casefold():v for k,v in row.items()}
            found = values.get((column+(str(rank) if rank else "")).casefold(),values.get(column.casefold()))
            if found is not None and found.strip() not in ("","_","-"):
                return found
        return None

    def name(self,group,uid):
        field={"units":"unam","abilities":"anam","items":"unam","upgrades":"gnam","effects":"fnam"}[group]
        name=self.value(group,uid,field) or next(
            (r["Name"] for r in reversed(list(self.stock.get((group,uid),{}).values())) if "Name" in r),uid
        )
        return re.sub(r"\|c[0-9a-fA-F]{8}|\|r","",str(name)).strip('" ')

    def production_tips(self):
        v=self.slots
        armor=["Light","Medium","Heavy","Fortified","Normal","Hero","Divine","Unarmored"]
        labels={}
        for slot,base in v["udg_base_type"].items():
            unit=v["udg_spawn_unit"][slot]
            # Map names are used when a stock unit has been renamed.
            u=self.name("units",unit)
            get=lambda arr:v["udg_unit_"+arr][slot]
            dice,sides,damage=get("att_num_dice"),get("att_dice_sides"),get("att_base")
            bn,bs,bb=get("bounty_num_dice"),get("bounty_dice_sides"),get("bounty_base")
            damage=f"{damage+dice:g}–{damage+dice*sides:g}"
            bounty=f"{bb+bn:g}–{bb+bn*bs:g}"
            attack=self.value("units",unit,"ua1t") or "See weapon"
            attack={"pierce":"Piercing"}.get(attack,str(attack).capitalize())
            lines=[f"|cff808080Spawned unit|r {u}",
                   f"|cff808080Spawn interval|r {v['ffgs_spawn_interval'][slot]:g}s",
                   "",
                   "|cff808080Normal spawn stats before research|r",
                   f"HP {get('HP'):g} | Armor {get('armor'):g} ({armor[get('armor_type')]}) | Range {get('range'):g}",
                   f"Damage {damage} ({attack}) | Attack interval {get('att_CD'):g}s",
                   f"Base bounty {bounty} gold | Unit level {get('level'):g}"]
            if slot==0:
                lines.append("Two per regular batch before Mass; one from Mass start. Bonus Mass batches are separate.")
                lines[-2]=f"Base bounty {bounty} gold | Unit level 1 early, 2 after the level-up timer"
            if unit=="nskf":
                lines+=["150 starting/max mana; regenerates 1 mana/sec.",
                        "Burning Arrows: +5 damage, 7 mana per shot.",
                        "Unholy Frenzy (Z): +50% attack speed, +10% movement, +25% damage taken for 8s; 40s cooldown.",
                        "5% spell damage reduction."]
            else:
                assigned=str(self.value("units",unit,"uabi")or "").split(",")
                names=list(dict.fromkeys(self.name("abilities",u) for u in assigned
                    if re.fullmatch(r"\w{4}",u) and (self.value("abilities",u,"anam") or self.stock.get(("abilities",u)))))
                names=[s for s in names if not re.fullmatch(r"\w{4}",s)]
                if names:
                    lines.append("|cff808080Abilities|r "+", ".join(names))
            # Preserve a prose description for units without a generated base
            # panel; keep unrelated upgrade controls and requirements intact.
            tip="|n".join(lines)
            assert base not in labels or labels[base]==tip,base
            labels[base]=tip
        return labels

    def plan(self):
        old = self.jass
        bases = self.production_tips()
        exact = {
            ("units","nskf",b"utub",0):"Undead ranged troop. Burning Arrows adds 5 damage for 7 mana per shot. Starts with 150/150 mana and regenerates 1 mana/sec. Unholy Frenzy trades damage taken for attack and movement speed. 5% spell damage reduction. Attacks ground and air.",
            ("abilities","A0GM",b"aub1",1):"Adds 5 damage to the attack and consumes 7 mana per shot. Autocast can be toggled. Range: 640.",
            ("abilities","A0GM",b"arut",0):"Burning Arrows adds 5 damage per enhanced attack for 7 mana. This troop version has one rank.",
            ("abilities","A0GM",b"atp1",1):"|cffffcc00X|r Burning Arrows",
            ("abilities","A00L",b"atp1",1):"|cffffcc00Z|r Unholy Frenzy",
            ("abilities","A00L",b"aub1",1):"For 8 seconds, this unit attacks 50% faster and moves 10% faster, but takes 25% more damage. No mana cost. Cooldown: 40 seconds.",
            ("abilities","A0BZ",b"aub1",1):"Reduces incoming spell damage by 5%.",
        }
        def number(ability,field,rank):
            return f"{float(self.value('abilities',ability,field,rank)):.6g}"
        exact["abilities","A0DG",b"arut",0] = "|n".join(
            f"Rank {rank}: {number('A0DG','Efk1',rank)} per non-mechanical enemy; radius {number('A0DG','aare',rank)}; cap {number('A0DG','Efk2',rank)} total; {number('A0DG','amcs',rank)} mana; {number('A0DG','acdn',rank)}s cooldown."
            for rank in range(1,7)
        )
        exact["abilities","A0CT",b"arut",0] = "|n".join(
            f"Rank {rank}: {number('A0CT','Ocr1',rank)}% critical chance; +{number('A0CT','Ocr3',rank)} damage; x{number('A0CT','Ocr2',rank)} multiplier; {float(self.value('abilities','A0CT','Ocr4',rank))*100:.4g}% evasion."
            for rank in range(1,7)
        )
        exact["abilities","A0D9",b"aub1",1] = "Increases movement speed by 50% and attack speed by 10% for 12 seconds."
        assert (self.value("units","nskf","umpm"),self.value("units","nskf","umpi"),self.value("units","nskf","umpr"))==(150,150,1.0)
        assert (self.value("abilities","A0GM","amcs",1),self.value("abilities","A0GM","Hfa1",1))==(7,5.0)
        assert self.value("abilities","A0GM","alev")==1
        self.changes=[]
        self.inventory=[]
        self.claims=[]
        required = set(exact)
        seen=set()
        def check_claims(entry,uid,field,rank,text):
            ranks=self.value("abilities",uid,"alev")
            if not ranks or not 1<=rank<=int(ranks):
                return text
            result=text
            for label, pattern in NUMERIC_CLAIMS.items():
                value=self.value("abilities",uid,CLAIM_FIELDS[label],rank)
                if value is None:
                    continue
                canonical=f"{float(value):.6g}"
                for match in pattern.finditer(text):
                    status="matches object field" if float(match["number"])==float(canonical) else "requires runtime review"
                    if status!="matches object field" and entry!="war3map.j" and (uid,label) in {("AREW","Mana"),("Arv2","Cooldown")}:
                        status="corrected from packed ability field"
                        result=pattern.sub(lambda m:m["prefix"]+canonical,result)
                    self.claims.append([entry,uid,field,rank,label,match["number"],canonical,status])
            return result
        for entry,(group,ext,parsed) in self.tables.items():
            for uid,parent,mod in self.walk(parsed):
                field,kind,raw,suffix=mod
                if field not in TIP_FIELDS[group] or kind!=3:
                    continue
                rank,column=struct.unpack_from("<ii",raw)if ext else(0,0)
                raw_text=raw[8 if ext else 0:-1].decode("utf8")
                text=resolve(raw_text,self.strings)
                key=(group,uid,field,rank)
                replacement=exact.get(key)
                note="targeted verified wording" if replacement is not None else "inventoried"
                if group=="units" and field==b"utub" and uid in bases:
                    replacement=bases[uid]
                    note="generated from actual production slot"
                if key in exact:
                    seen.add(key)
                if group=="abilities" and field==b"aub1" and replacement is None:
                    checked=check_claims(entry,uid,field.decode(),rank,text)
                    if checked!=text:
                        replacement=checked
                        note="fixed verified cast resource or timing label"
                # Fix an explicit wrong rank in a rank-specific button. The
                # learn/cast descriptions are not blindly rewritten.
                if replacement is None and field==b"atp1" and rank>1 and "Level 1" in text:
                    count=self.value("abilities",uid,"alev")
                    if count is not None and rank<=int(count) and re.search(r"\[\s*(?:\|c[0-9a-fA-F]{8})?Level 1\b",text):
                        replacement=re.sub(r"\bLevel 1\b",f"Level {rank}",text,count=1)
                        note="button rank corrected to stored active rank"
                self.inventory.append([entry,uid,field.decode(),rank,column,note,len(TOK.findall(text)),text])
                if replacement is not None and replacement!=text:
                    assert not re.search(r"\b\d+\.\d+\.\d+",replacement), (entry,uid,replacement)
                    self.changes.append([entry,uid,field.decode(),rank,column,note,text,replacement])
                    packed=replacement.encode("utf8")
                    assert len(packed)<1024
                    mod[2]=raw[:8 if ext else 0]+packed+b"\0"
        # Add missing active unit/ability labels only in their existing Skin
        # record so we do not change non-tooltip data or add objects.
        for group, uid, field, rank in sorted(required-seen):
            entry="war3mapSkin."+EXT[group]
            _,ext,parsed=self.tables[entry]
            hits=[]
            for tab in parsed[1]:
                for h,mods in tab:
                    if (h[4:8] if h[4:8]!=bytes(4) else h[:4]).decode()==uid:
                        hits.append(mods)
            assert len(hits)==1,(entry,uid)
            text=exact[group,uid,field,rank]
            hits[0].append([field,3,(struct.pack("<ii",rank,0)if ext else b"")+text.encode()+b"\0",bytes(4)])
            self.changes.append([entry,uid,field.decode(),rank,0,"added missing tooltip field","",text])
        # Record every literal runtime write. Those are a distinct text source
        # and intentionally left alone unless a traced override requires a fix.
        for m in LITERAL.finditer(old):
            self.inventory.append(["war3map.j",m[2],m[1].split("(")[0].split()[-1],int(m[6])+1,0,
                                   "literal runtime override; inventoried",len(TOK.findall(m[4])),m[4]])
            if m[1]=="call BlzSetAbilityExtendedTooltip('":
                check_claims("war3map.j",m[2],"BlzSetAbilityExtendedTooltip",int(m[6])+1,m[4][1:-1])
        patched={n:dump(t)for n,(_,_,t)in self.tables.items()}
        return {n:b for n,b in patched.items()if b!=self.blobs[n]}


def tsv(path,header,rows):
    with path.open("w",encoding="utf-8-sig",newline="")as f:
        writer=csv.writer(f,delimiter="\t")
        writer.writerow(header);writer.writerows(rows)


def encode_gameplay(blob,group,extended):
    parsed=parse_object_data(blob,extended)
    for table in parsed[1]:
        for _,mods in table:
            mods[:]=[m for m in mods if m[0] not in TIP_FIELDS[group] or m[1]!=3]
    return dump(parsed)


def build():
    if not BASE.exists():
        assert sha(ACTIVE/PREVIOUS)==sha(MAPS/"799X"/PREVIOUS)==PREVIOUS_SHA
        BASE.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ACTIVE/PREVIOUS,BASE)
    assert sha(BASE)==PREVIOUS_SHA
    assert not OUTPUT.exists()
    before_source=checks.protected_sources()
    with Archive(CFG["stormlib"],BASE)as a:
        review=Review(a)
        payloads=review.plan()
        info=a.read("war3map.w3i")
        payloads["war3map.w3i"]=info[:28]+TITLE.encode()+info[info.index(0,28):]
        payloads["war3map.j"]=a.read("war3map.j")
    for entry,(group,ext,_) in review.tables.items():
        if entry in payloads:
            assert encode_gameplay(payloads[entry],group,ext)==encode_gameplay(review.blobs[entry],group,ext),entry
    source=HERE/"src"
    source.mkdir(exist_ok=True)
    for entry,blob in payloads.items():
        (source/entry).write_bytes(blob)
    meta=dict(map_type="799X",release=PREVIOUS,sha256=PREVIOUS_SHA,source_overlay=True,
              source_payloads=len(payloads),output=FILENAME)
    (HERE/"project.json").write_text(json.dumps(meta,indent=2),encoding="utf8")
    dest=STAGE/"projects/799x"
    (dest/"release").mkdir(parents=True,exist_ok=True)
    shutil.copy2(BASE,dest/"release"/PREVIOUS)
    shutil.copytree(source,dest/"src",dirs_exist_ok=True)
    shutil.copy2(HERE/"project.json",dest/"project.json")
    shutil.copy2(ROOT/"tools.local.json",STAGE/"tools.local.json")
    build_map.ROOT=STAGE
    build_map.build("799x",FILENAME)
    evidence=HERE/"evidence"
    evidence.mkdir(exist_ok=True)
    with Archive(CFG["stormlib"],BASE)as old,Archive(CFG["stormlib"],OUTPUT)as new:
        for entry,blob in payloads.items():
            assert new.read(entry)==blob
        for arc in (old,new):
            for entry in set(payloads)|{"(attributes)","(listfile)"}:
                try:
                    arc.read(entry)
                except KeyError:
                    pass
        old_names=checks.enumerate_entries(old)
        changed=[n for n in old_names if n not in ("(attributes)","(listfile)","(signature)") and old.read(n)!=new.read(n)]
        assert set(changed)==set(payloads)-{"war3map.j"}
        assert len(old_names)==len(checks.enumerate_entries(new))
        final=Review(new)
        assert not final.plan(),final.changes[:10]
        assert final.jass==review.jass
    assert before_source==checks.protected_sources()
    checks_report=dict(output=FILENAME,sha256=sha(OUTPUT),predecessor_sha256=PREVIOUS_SHA,
                       archive_entries_checked=len(old_names),changed_payloads=changed,
                       inventory_rows=len(final.inventory),edits=len(review.changes),
                       categories=dict(Counter(r[5] for r in review.changes)),
                       rewritten_production_bases=len({r[1] for r in review.changes if r[5]=="generated from actual production slot"}),
                       tooltip_source_counts=dict(Counter(r[0] for r in final.inventory)),
                       rows_with_editor_tokens=sum(r[6]>0 for r in final.inventory),
                       literal_runtime_rows=sum(r[0]=="war3map.j" for r in final.inventory),
                       original_object_non_tooltip_bytes_identical=True,jass_identical=True,
                       stock_cache_version=review.game_version,live_test=False)
    (evidence/"Verification.json").write_text(json.dumps(checks_report,indent=2),encoding="utf8")
    tsv(evidence/"Tooltip-changes.tsv",["Payload","Object","Field","Rank","Column","Reason","Before","After"],review.changes)
    tsv(evidence/"Tooltip-inventory.tsv",["Payload","Object","Field","Rank","Column","Review disposition","Editor tokens","Visible text or JASS literal"],final.inventory)
    tsv(evidence/"Cast-number-checks.tsv",["Payload","Object","Field","Rank","Label","Tooltip","Object field","Disposition"],final.claims)
    print(json.dumps(checks_report,indent=2))


def verify_install():
    evidence=HERE/"evidence"
    expected=json.loads((evidence/"Verification.json").read_bytes())["sha256"]
    installed=[]
    for directory in (ACTIVE,MAPS/"799X"):
        active=[p for p in directory.iterdir()if p.is_file() and p.suffix.lower()in (".w3x",".w3m")]
        assert len(active)==1 and active[0].name==FILENAME and sha(active[0])==expected,directory
        installed.append(str(active[0]))
    archived=[]
    for directory in (ACTIVE/"Test Archives",MAPS/"Archive/799X"):
        for name,digest in ((PREVIOUS,PREVIOUS_SHA),(SUPERSEDED,SUPERSEDED_SHA)):
            matches=[p for p in directory.rglob(name)if sha(p)==digest]
            assert matches,(directory,name)
            archived.append(str(matches[0]))
    delivery=dict(installed=installed,sha256=expected,archived_predecessor=archived)
    (evidence/"Delivery.json").write_text(json.dumps(delivery,indent=2),encoding="utf8")
    print(json.dumps(delivery,indent=2))


if __name__=="__main__":
    if sys.argv[1:]==["--verify-install"]:
        verify_install()
    else:
        assert not sys.argv[1:],"Use no arguments to build, or --verify-install."
        build()
