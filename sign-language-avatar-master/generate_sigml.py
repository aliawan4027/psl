#!/usr/bin/env python3
"""
Generate HamNoSys SiGML files for every word.
Uses hns_sign format with correct grammar order:
  <shape/> <extfidir/> <palm/> <hamshouldertop/> [<hamsymmlr/>] <movement/>

This is what CWASA's HtoG pipeline (XSLT) can parse and animate.
"""
import re
from pathlib import Path

ROOT = Path(__file__).parent
OUT  = ROOT / "web-simulator" / "sigml"
OUT.mkdir(parents=True, exist_ok=True)

L   = "<hamshouldertop/>"
EU  = "<hamextfingeru/>"
ED  = "<hamextfingerd/>"
EO  = "<hamextfingero/>"
B   = "<hamsymmlr/>"
MO  = "<hammoveo/><hamsmallmod/>"
MOL = "<hammoveo/><hamlargemod/>"
MU  = "<hammoveu/><hamsmallmod/>"
MUL = "<hammoveu/><hamlargemod/>"
MD  = "<hammoved/><hamsmallmod/>"
MDL = "<hammoved/><hamlargemod/>"
MI  = "<hammovei/><hamsmallmod/>"
MIL = "<hammovei/><hamlargemod/>"
MR  = "<hammoveo/><hamrepeatmod/>"
MRU = "<hammoveu/><hamrepeatmod/>"
MC  = "<hamcircle/>"
MS  = "<hamshake/>"
MN  = "<hamnomotion/>"
MF  = "<hamflip/>"
MRT = "<hamrotate/>"

def sg(gloss, body):
    return (
        f'<sigml>\n'
        f'    <hns_sign gloss="{gloss}">\n'
        f'        <hamnosys_nonmanual>\n'
        f'        </hamnosys_nonmanual>\n'
        f'        <hamnosys_manual>\n'
        f'            {body}\n'
        f'        </hamnosys_manual>\n'
        f'    </hns_sign>\n'
        f'</sigml>\n'
    )

# shape + EU + palm + location + [both] + movement
WORDS = {
    "hello":       sg("hello",       f"<hamflathand/>{EU}<hampalml/>{L}{B}{MO}"),
    "hi":          sg("hi",          f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "goodbye":     sg("goodbye",     f"<hamflathand/>{EU}<hampalmdl/>{L}{B}{MOL}"),
    "please":      sg("please",      f"<hamflathand/>{EU}<hampalml/>{L}{B}{MRU}"),
    "thankyou":    sg("thankyou",    f"<hamflathand/>{EU}<hampalml/>{L}{MO}"),
    "thank":       sg("thank",       f"<hamflathand/>{EU}<hampalmdl/>{L}{MO}"),
    "sorry":       sg("sorry",       f"<hamfist/>{EU}<hampalml/>{L}{MC}"),
    "yes":         sg("yes",         f"<hamfist/>{EU}<hampalmu/>{L}{B}{MRU}"),
    "no":          sg("no",          f"<hamfinger23/>{EU}<hampalml/>{L}{MS}"),
    "welcome":     sg("welcome",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MI}"),
    "mother":      sg("mother",      f"<hamfinger2345/><hamthumboutmod/>{EU}<hampalmu/>{L}{MD}"),
    "father":      sg("father",      f"<hamfinger2345/><hamthumboutmod/>{EU}<hampalml/>{L}{MU}"),
    "sister":      sg("sister",      f"<hamfinger2/><hamthumboutmod/>{EU}<hampalmu/>{L}{MD}"),
    "brother":     sg("brother",     f"<hamfinger2/><hamthumboutmod/>{EU}<hampalml/>{L}{MU}"),
    "son":         sg("son",         f"<hamfinger2/>{EU}<hampalmdl/>{L}{MU}"),
    "daughter":    sg("daughter",    f"<hamfinger2/>{ED}<hampalmu/>{L}{MD}"),
    "family":      sg("family",      f"<hamfinger2345/><hamthumboutmod/>{EU}<hampalmu/>{L}{B}{MC}"),
    "child":       sg("child",       f"<hamflathand/>{ED}<hampalmd/>{L}{MD}"),
    "children":    sg("children",    f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MDL}"),
    "baby":        sg("baby",        f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MRT}"),
    "wife":        sg("wife",        f"<hamfinger23/><hamthumboutmod/>{EU}<hampalmu/>{L}{MI}"),
    "husband":     sg("husband",     f"<hamfinger23/><hamthumboutmod/>{EU}<hampalml/>{L}{MI}"),
    "girl":        sg("girl",        f"<hamfinger2/>{EU}<hampalmu/>{L}{MD}"),
    "boy":         sg("boy",         f"<hamfinger2/>{EU}<hampalml/>{L}{MD}"),
    "woman":       sg("woman",       f"<hamflathand/>{ED}<hampalmdl/>{L}{MDL}"),
    "man":         sg("man",         f"<hamflathand/>{EU}<hampalmdl/>{L}{MUL}"),
    "person":      sg("person",      f"<hamfinger2/>{EU}<hampalml/>{L}{MD}"),
    "people":      sg("people",      f"<hamfinger2345/>{EU}<hampalmu/>{L}{B}{MO}"),
    "friend":      sg("friend",      f"<hamfinger23spread/>{EU}<hampalml/>{L}{B}{MI}"),
    "neighbor":    sg("neighbor",    f"<hamflathand/>{EU}<hampalml/>{L}{B}{MI}"),
    "uncle":       sg("uncle",       f"<hamfinger2/><hamthumboutmod/>{EU}<hampalmdl/>{L}{MD}"),
    "aunt":        sg("aunt",        f"<hamfinger2/><hamthumboutmod/>{EU}<hampalmu/>{L}{MU}"),
    "grandmother": sg("grandmother", f"<hamfinger2345/><hamthumboutmod/>{EU}<hampalmu/>{L}{B}{MDL}"),
    "grandfather": sg("grandfather", f"<hamfinger2345/><hamthumboutmod/>{EU}<hampalml/>{L}{B}{MUL}"),
    "teacher":     sg("teacher",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MOL}"),
    "happy":       sg("happy",       f"<hamflathand/>{EU}<hampalml/>{L}{B}{MUL}"),
    "sad":         sg("sad",         f"<hamfinger23/>{ED}<hampalml/>{L}{MDL}"),
    "sadness":     sg("sadness",     f"<hamfinger23/>{ED}<hampalmdl/>{L}{B}{MDL}"),
    "love":        sg("love",        f"<hamfist/>{EU}<hampalml/>{L}{B}{MIL}"),
    "fear":        sg("fear",        f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MS}"),
    "worry":       sg("worry",       f"<hamfinger2345/>{EU}<hampalmdl/>{L}{MS}"),
    "cry":         sg("cry",         f"<hamfinger2/>{ED}<hampalmdl/>{L}{B}{MD}{MR}"),
    "laugh":       sg("laugh",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MO}"),
    "smile":       sg("smile",       f"<hamfinger23/>{EU}<hampalmdl/>{L}{MO}"),
    "angry":       sg("angry",       f"<hamfinger2345/>{EU}<hampalmd/>{L}{B}{MD}"),
    "anger":       sg("anger",       f"<hamfinger2345/>{EU}<hampalmd/>{L}{B}{MS}"),
    "hope":        sg("hope",        f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "pain":        sg("pain",        f"<hamfinger2/>{EU}<hampalmu/>{L}{B}{MI}"),
    "tired":       sg("tired",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MDL}"),
    "proud":       sg("proud",       f"<hamfist/><hamthumboutmod/>{EU}<hampalml/>{L}{MU}"),
    "joy":         sg("joy",         f"<hamflathand/>{EU}<hampalml/>{L}{B}{MUL}"),
    "peace":       sg("peace",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MN}"),
    "courage":     sg("courage",     f"<hamfist/>{EU}<hampalml/>{L}{B}{MU}"),
    "grief":       sg("grief",       f"<hamfist/>{EU}<hampalmd/>{L}{B}{MDL}"),
    "relief":      sg("relief",      f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MUL}"),
    "trust":       sg("trust",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MI}"),
    "sorrow":      sg("sorrow",      f"<hamfinger23/>{ED}<hampalml/>{L}{B}{MDL}"),
    "mourning":    sg("mourning",    f"<hamfist/>{EU}<hampalmd/>{L}{B}{MDL}"),
    "resilience":  sg("resilience",  f"<hamfist/>{EU}<hampalml/>{L}{B}{MUL}"),
    "warmth":      sg("warmth",      f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "laughter":    sg("laughter",    f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MOL}"),
    "tears":       sg("tears",       f"<hamfinger2/>{ED}<hampalmdl/>{L}{MD}{MR}"),
    "uncertainty": sg("uncertainty", f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MS}"),
    "certainty":   sg("certainty",   f"<hamfist/><hamthumboutmod/>{EU}<hampalml/>{L}{B}{MO}"),
    "solace":      sg("solace",      f"<hamflathand/>{EU}<hampalml/>{L}{B}{MU}"),
    "go":          sg("go",          f"<hamflathand/>{EU}<hampalml/>{L}{MO}"),
    "come":        sg("come",        f"<hamflathand/>{EU}<hampalml/>{L}{MI}"),
    "walk":        sg("walk",        f"<hamfinger23/>{ED}<hampalml/>{L}{B}{MR}"),
    "run":         sg("run",         f"<hamfinger23/>{ED}<hampalmu/>{L}{B}{MOL}"),
    "sit":         sg("sit",         f"<hamfinger23/>{ED}<hampalmu/>{L}{B}{MD}"),
    "stand":       sg("stand",       f"<hamfinger23/>{ED}<hampalml/>{L}{B}{MU}"),
    "eat":         sg("eat",         f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MRU}"),
    "drink":       sg("drink",       f"<hamfist/><hamthumboutmod/>{EU}<hampalml/>{L}{MU}"),
    "sleep":       sg("sleep",       f"<hamflathand/>{EU}<hampalml/>{L}{B}{MN}"),
    "help":        sg("help",        f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "work":        sg("work",        f"<hamfist/>{EU}<hampalmd/>{L}{B}{MR}"),
    "play":        sg("play",        f"<hamfinger25/>{EU}<hampalml/>{L}{B}{MRT}"),
    "read":        sg("read",        f"<hamfinger2/>{ED}<hampalmdl/>{L}{MR}"),
    "write":       sg("write",       f"<hamfinger23/>{ED}<hampalmd/>{L}{MO}"),
    "talk":        sg("talk",        f"<hamflathand/>{EU}<hampalml/>{L}{MO}"),
    "say":         sg("say",         f"<hamfinger2/>{EU}<hampalmdl/>{L}{MO}"),
    "tell":        sg("tell",        f"<hamfinger2/>{EU}<hampalmu/>{L}{MO}"),
    "ask":         sg("ask",         f"<hamfinger2/>{EU}<hampalml/>{L}{MI}"),
    "know":        sg("know",        f"<hamflathand/>{EU}<hampalml/>{L}{MI}"),
    "think":       sg("think",       f"<hamfinger2/>{EU}<hampalmdl/>{L}{MC}"),
    "want":        sg("want",        f"<hamfinger2345/><hamthumboutmod/>{EU}<hampalmu/>{L}{B}{MI}"),
    "give":        sg("give",        f"<hamflathand/>{EU}<hampalmu/>{L}{MO}"),
    "take":        sg("take",        f"<hamflathand/>{ED}<hampalmd/>{L}{MI}"),
    "make":        sg("make",        f"<hamfist/>{EU}<hampalml/>{L}{B}{MC}"),
    "see":         sg("see",         f"<hamfinger23/>{ED}<hampalmdl/>{L}{MO}"),
    "look":        sg("look",        f"<hamfinger23/>{ED}<hampalmu/>{L}{MO}"),
    "hear":        sg("hear",        f"<hamfinger2/>{EU}<hampalml/>{L}{MI}"),
    "wait":        sg("wait",        f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MN}"),
    "stop":        sg("stop",        f"<hamflathand/>{EU}<hampalml/>{L}{B}{MU}"),
    "start":       sg("start",       f"<hamfinger2/>{EU}<hampalmu/>{L}{MO}"),
    "finish":      sg("finish",      f"<hamfinger2345/>{EU}<hampalmu/>{L}{B}{MF}"),
    "return":      sg("return",      f"<hamflathand/>{EU}<hampalml/>{L}{MIL}"),
    "pay":         sg("pay",         f"<hamflathand/>{ED}<hampalmd/>{L}{MR}"),
    "buy":         sg("buy",         f"<hamflathand/>{EU}<hampalmu/>{L}{MI}"),
    "sell":        sg("sell",        f"<hamflathand/>{ED}<hampalmd/>{L}{MO}"),
    "cook":        sg("cook",        f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MR}"),
    "open":        sg("open",        f"<hamflathand/>{EU}<hampalml/>{L}{B}{MRT}"),
    "close":       sg("close",       f"<hamflathand/>{EU}<hampalml/>{L}{B}{MI}"),
    "hold":        sg("hold",        f"<hamfist/>{EU}<hampalmu/>{L}{B}{MN}"),
    "carry":       sg("carry",       f"<hamfist/>{EU}<hampalmu/>{L}{B}{MO}"),
    "send":        sg("send",        f"<hamflathand/>{EU}<hampalml/>{L}{MOL}"),
    "find":        sg("find",        f"<hamfinger2/><hamthumboutmod/>{EU}<hampalmdl/>{L}{MD}"),
    "meet":        sg("meet",        f"<hamfinger23/>{EU}<hampalml/>{L}{B}{MI}"),
    "leave":       sg("leave",       f"<hamflathand/>{EU}<hampalmdl/>{L}{MOL}"),
    "save":        sg("save",        f"<hamfist/>{EU}<hampalml/>{L}{B}{MI}"),
    "share":       sg("share",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MR}"),
    "hug":         sg("hug",         f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MIL}"),
    "pray":        sg("pray",        f"<hamflathand/>{EU}<hampalml/>{L}{B}{MI}"),
    "forget":      sg("forget",      f"<hamflathand/>{ED}<hampalmd/>{L}{MO}"),
    "remember":    sg("remember",    f"<hamfist/>{EU}<hampalml/>{L}{MI}"),
    "learn":       sg("learn",       f"<hamflathand/>{EU}<hampalml/>{L}{MI}"),
    "teach":       sg("teach",       f"<hamflathand/>{EU}<hampalmu/>{L}{MO}"),
    "show":        sg("show",        f"<hamflathand/>{EU}<hampalmu/>{L}{MO}"),
    "decide":      sg("decide",      f"<hamfist/>{EU}<hampalmd/>{L}{B}{MD}"),
    "accept":      sg("accept",      f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MI}"),
    "protect":     sg("protect",     f"<hamflathand/>{EU}<hampalml/>{L}{B}{MIL}"),
    "bring":       sg("bring",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MIL}"),
    "follow":      sg("follow",      f"<hamfinger2/>{EU}<hampalml/>{L}{MO}"),
    "listen":      sg("listen",      f"<hamflathand/>{EU}<hampalml/>{L}{MI}"),
    "speak":       sg("speak",       f"<hamflathand/>{EU}<hampalml/>{L}{B}{MO}"),
    "study":       sg("study",       f"<hamflathand/>{ED}<hampalmd/>{L}{MI}"),
    "pass":        sg("pass",        f"<hamflathand/>{EU}<hampalmdl/>{L}{MOL}"),
    "win":         sg("win",         f"<hamfist/><hamthumboutmod/>{EU}<hampalml/>{L}{B}{MUL}"),
    "settle":      sg("settle",      f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MDL}"),
    "fill":        sg("fill",        f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MIL}"),
    "notice":      sg("notice",      f"<hamfinger23/>{ED}<hampalmu/>{L}{MO}"),
    "realize":     sg("realize",     f"<hamflathand/>{EU}<hampalml/>{L}{B}{MI}"),
    "gather":      sg("gather",      f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MIL}"),
    "celebrate":   sg("celebrate",   f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MOL}"),
    "watch":       sg("watch",       f"<hamfinger23/>{ED}<hampalmu/>{L}{MO}"),
    "wander":      sg("wander",      f"<hamflathand/>{EU}<hampalml/>{L}{B}{MOL}"),
    "struggle":    sg("struggle",    f"<hamfist/>{EU}<hampalml/>{L}{B}{MS}"),
    "helping":     sg("helping",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MRU}"),
    "spending":    sg("spending",    f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MR}"),
    "standing":    sg("standing",    f"<hamfinger23/>{ED}<hampalml/>{L}{B}{MU}"),
    "received":    sg("received",    f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MIL}"),
    "passed":      sg("passed",      f"<hamflathand/>{EU}<hampalmdl/>{L}{MOL}"),
    "gathered":    sg("gathered",    f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MIL}"),
    "sharing":     sg("sharing",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MR}"),
    "turned":      sg("turned",      f"<hamflathand/>{EU}<hampalml/>{L}{B}{MRT}"),
    "smiled":      sg("smiled",      f"<hamfinger23/>{EU}<hampalmdl/>{L}{MO}"),
    "nodded":      sg("nodded",      f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MR}"),
    "watching":    sg("watching",    f"<hamfinger23/>{ED}<hampalmu/>{L}{MR}"),
    "seeking":     sg("seeking",     f"<hamfinger2/><hamthumboutmod/>{EU}<hampalmdl/>{L}{MO}"),
    "returning":   sg("returning",   f"<hamflathand/>{EU}<hampalml/>{L}{MIL}"),
    "fixed":       sg("fixed",       f"<hamfinger23/>{ED}<hampalmu/>{L}{MN}"),
    "sat":         sg("sat",         f"<hamfinger23/>{ED}<hampalmu/>{L}{B}{MD}"),
    "home":        sg("home",        f"<hamflathand/>{EU}<hampalml/>{L}{MI}"),
    "house":       sg("house",       f"<hamflathand/>{EU}<hampalml/>{L}{B}{MU}"),
    "school":      sg("school",      f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MO}"),
    "hospital":    sg("hospital",    f"<hamfinger2/>{EU}<hampalmdl/>{L}{B}{MI}"),
    "market":      sg("market",      f"<hamfist/>{EU}<hampalmd/>{L}{B}{MR}"),
    "mosque":      sg("mosque",      f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MI}"),
    "temple":      sg("temple",      f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "city":        sg("city",        f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MC}"),
    "village":     sg("village",     f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MD}"),
    "road":        sg("road",        f"<hamfinger23/>{ED}<hampalmu/>{L}{B}{MO}"),
    "street":      sg("street",      f"<hamfinger23/>{ED}<hampalml/>{L}{B}{MOL}"),
    "room":        sg("room",        f"<hamflathand/>{EU}<hampalml/>{L}{B}{MC}"),
    "door":        sg("door",        f"<hamflathand/>{EU}<hampalmdl/>{L}{MRT}"),
    "shop":        sg("shop",        f"<hamfist/>{EU}<hampalmd/>{L}{B}{MO}"),
    "bakery":      sg("bakery",      f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MRU}"),
    "courtyard":   sg("courtyard",   f"<hamflathand/>{EU}<hampalml/>{L}{B}{MC}"),
    "fireplace":   sg("fireplace",   f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MUL}"),
    "lahore":      sg("lahore",      f"<hamfinger2/>{EU}<hampalmdl/>{L}{B}{MD}"),
    "karachi":     sg("karachi",     f"<hamfinger2/>{EU}<hampalml/>{L}{B}{MO}"),
    "pakistan":    sg("pakistan",    f"<hamfist/><hamthumboutmod/>{EU}<hampalml/>{L}{B}{MI}"),
    "outskirts":   sg("outskirts",   f"<hamflathand/>{EU}<hampalml/>{L}{B}{MOL}"),
    "field":       sg("field",       f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MOL}"),
    "fields":      sg("fields",      f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MOL}"),
    "book":        sg("book",        f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MF}"),
    "money":       sg("money",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MR}"),
    "food":        sg("food",        f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MRU}"),
    "water":       sg("water",       f"<hamfinger2345/><hamthumboutmod/>{EU}<hampalml/>{L}{MU}"),
    "tea":         sg("tea",         f"<hamfist/><hamthumboutmod/>{EU}<hampalmdl/>{L}{MU}"),
    "milk":        sg("milk",        f"<hamfist/>{EU}<hampalml/>{L}{B}{MRU}"),
    "bread":       sg("bread",       f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MO}"),
    "clothes":     sg("clothes",     f"<hamflathand/>{EU}<hampalml/>{L}{B}{MC}"),
    "medicine":    sg("medicine",    f"<hamfinger2/>{EU}<hampalmdl/>{L}{MU}"),
    "bus":         sg("bus",         f"<hamfist/>{EU}<hampalml/>{L}{B}{MOL}"),
    "car":         sg("car",         f"<hamfist/>{EU}<hampalmdl/>{L}{B}{MO}"),
    "today":       sg("today",       f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MD}"),
    "tomorrow":    sg("tomorrow",    f"<hamfinger2/>{EU}<hampalmdl/>{L}{MO}"),
    "yesterday":   sg("yesterday",   f"<hamfinger2/>{EU}<hampalml/>{L}{MI}"),
    "morning":     sg("morning",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MUL}"),
    "evening":     sg("evening",     f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MDL}"),
    "night":       sg("night",       f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MD}"),
    "day":         sg("day",         f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MN}"),
    "year":        sg("year",        f"<hamfinger2345/>{EU}<hampalml/>{L}{MC}"),
    "always":      sg("always",      f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MC}"),
    "never":       sg("never",       f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MS}"),
    "now":         sg("now",         f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MD}"),
    "soon":        sg("soon",        f"<hamflathand/>{EU}<hampalml/>{L}{MO}"),
    "early":       sg("early",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "again":       sg("again",       f"<hamfinger2/>{EU}<hampalml/>{L}{MR}"),
    "before":      sg("before",      f"<hamflathand/>{EU}<hampalml/>{L}{MI}"),
    "after":       sg("after",       f"<hamflathand/>{EU}<hampalml/>{L}{MO}"),
    "later":       sg("later",       f"<hamflathand/>{EU}<hampalmdl/>{L}{MO}"),
    "moment":      sg("moment",      f"<hamfinger2/>{EU}<hampalmdl/>{L}{MN}"),
    "tonight":     sg("tonight",     f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MN}"),
    "good":        sg("good",        f"<hamfinger2/><hamthumboutmod/>{EU}<hampalmu/>{L}{B}{MU}"),
    "bad":         sg("bad",         f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MD}"),
    "big":         sg("big",         f"<hamflathand/>{EU}<hampalml/>{L}{B}{MOL}"),
    "small":       sg("small",       f"<hamflathand/>{EU}<hampalml/>{L}{B}{MI}"),
    "new":         sg("new",         f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "old":         sg("old",         f"<hamfinger2345/>{EU}<hampalml/>{L}{MDL}"),
    "beautiful":   sg("beautiful",   f"<hamflathand/>{EU}<hampalml/>{L}{B}{MC}"),
    "difficult":   sg("difficult",   f"<hamfist/>{EU}<hampalml/>{L}{B}{MS}"),
    "easy":        sg("easy",        f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MO}"),
    "important":   sg("important",   f"<hamfinger2/>{EU}<hampalmdl/>{L}{B}{MU}"),
    "right":       sg("right",       f"<hamfinger2/><hamthumboutmod/>{EU}<hampalmu/>{L}{B}{MU}"),
    "wrong":       sg("wrong",       f"<hamfist/>{EU}<hampalmd/>{L}{B}{MD}"),
    "much":        sg("much",        f"<hamflathand/>{EU}<hampalml/>{L}{B}{MOL}"),
    "more":        sg("more",        f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "quiet":       sg("quiet",       f"<hamflathand/>{EU}<hampalml/>{L}{B}{MN}"),
    "strong":      sg("strong",      f"<hamfist/>{EU}<hampalml/>{L}{B}{MN}"),
    "heavy":       sg("heavy",       f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MDL}"),
    "light":       sg("light",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MUL}"),
    "simple":      sg("simple",      f"<hamflathand/>{EU}<hampalmdl/>{L}{B}{MO}"),
    "modest":      sg("modest",      f"<hamflathand/>{ED}<hampalmd/>{L}{MD}"),
    "pale":        sg("pale",        f"<hamflathand/>{EU}<hampalml/>{L}{MN}"),
    "silent":      sg("silent",      f"<hamflathand/>{EU}<hampalml/>{L}{B}{MN}"),
    "slow":        sg("slow",        f"<hamflathand/>{EU}<hampalml/>{L}{MI}"),
    "deeply":      sg("deeply",      f"<hamfinger2/>{ED}<hampalmd/>{L}{MDL}"),
    "gently":      sg("gently",      f"<hamflathand/>{EU}<hampalmu/>{L}{MO}"),
    "softly":      sg("softly",      f"<hamflathand/>{EU}<hampalml/>{L}{MO}"),
    "slowly":      sg("slowly",      f"<hamflathand/>{EU}<hampalml/>{L}{MI}"),
    "quietly":     sg("quietly",     f"<hamflathand/>{EU}<hampalml/>{L}{MN}"),
    "joyous":      sg("joyous",      f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MUL}"),
    "somber":      sg("somber",      f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MD}"),
    "vibrant":     sg("vibrant",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MOL}"),
    "familiar":    sg("familiar",    f"<hamflathand/>{EU}<hampalmu/>{L}{MI}"),
    "eid":         sg("eid",         f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MUL}"),
    "ramadan":     sg("ramadan",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MUL}"),
    "zakat":       sg("zakat",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MO}"),
    "charity":     sg("charity",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MOL}"),
    "islamic":     sg("islamic",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "mercy":       sg("mercy",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MD}"),
    "forgiveness": sg("forgiveness", f"<hamflathand/>{EU}<hampalml/>{L}{B}{MI}"),
    "worship":     sg("worship",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MI}"),
    "respect":     sg("respect",     f"<hamflathand/>{EU}<hampalml/>{L}{B}{MD}"),
    "sacrifice":   sg("sacrifice",   f"<hamfist/>{EU}<hampalmd/>{L}{B}{MDL}"),
    "prayer":      sg("prayer",      f"<hamflathand/>{EU}<hampalml/>{L}{B}{MI}"),
    "blessing":    sg("blessing",    f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MD}"),
    "unity":       sg("unity",       f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MIL}"),
    "faith":       sg("faith",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MN}"),
    "wisdom":      sg("wisdom",      f"<hamfinger2/>{EU}<hampalmdl/>{L}{B}{MC}"),
    "strength":    sg("strength",    f"<hamfist/>{EU}<hampalml/>{L}{B}{MU}"),
    "dignity":     sg("dignity",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MUL}"),
    "kindness":    sg("kindness",    f"<hamflathand/>{EU}<hampalml/>{L}{B}{MO}"),
    "generosity":  sg("generosity",  f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MOL}"),
    "one":         sg("one",         f"<hamfinger2/>{EU}<hampalml/>{L}{B}{MN}"),
    "two":         sg("two",         f"<hamfinger23/>{EU}<hampalml/>{L}{B}{MN}"),
    "three":       sg("three",       f"<hamfinger234/>{EU}<hampalml/>{L}{B}{MN}"),
    "four":        sg("four",        f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MN}"),
    "five":        sg("five",        f"<hamfinger2345/><hamthumboutmod/>{EU}<hampalml/>{L}{B}{MN}"),
    "first":       sg("first",       f"<hamfinger2/>{EU}<hampalmdl/>{L}{B}{MU}"),
    "last":        sg("last",        f"<hamfinger5/>{EU}<hampalml/>{L}{B}{MD}"),
    "news":        sg("news",        f"<hamflathand/>{EU}<hampalml/>{L}{B}{MO}"),
    "heart":       sg("heart",       f"<hamfist/>{EU}<hampalml/>{L}{B}{MI}"),
    "mind":        sg("mind",        f"<hamfinger2/>{EU}<hampalmdl/>{L}{MC}"),
    "face":        sg("face",        f"<hamflathand/>{EU}<hampalml/>{L}{B}{MC}"),
    "hand":        sg("hand",        f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MN}"),
    "hands":       sg("hands",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MR}"),
    "eyes":        sg("eyes",        f"<hamfinger23/>{ED}<hampalmd/>{L}{MN}"),
    "sun":         sg("sun",         f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MUL}"),
    "sky":         sg("sky",         f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MOL}"),
    "shadow":      sg("shadow",      f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MDL}"),
    "flower":      sg("flower",      f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "window":      sg("window",      f"<hamflathand/>{EU}<hampalml/>{L}{B}{MRT}"),
    "meal":        sg("meal",        f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MR}"),
    "memory":      sg("memory",      f"<hamfist/>{EU}<hampalml/>{L}{B}{MI}"),
    "community":   sg("community",   f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MC}"),
    "connection":  sg("connection",  f"<hamfinger23/>{EU}<hampalml/>{L}{B}{MI}"),
    "opportunity": sg("opportunity", f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MO}"),
    "reason":      sg("reason",      f"<hamfinger2/>{EU}<hampalmdl/>{L}{MO}"),
    "support":     sg("support",     f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "loss":        sg("loss",        f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MDL}"),
    "way":         sg("way",         f"<hamflathand/>{EU}<hampalml/>{L}{MO}"),
    "something":   sg("something",   f"<hamfinger2/>{EU}<hampalmdl/>{L}{MO}"),
    "nothing":     sg("nothing",     f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MS}"),
    "everyone":    sg("everyone",    f"<hamfinger2345/>{EU}<hampalmu/>{L}{B}{MC}"),
    "life":        sg("life",        f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MUL}"),
    "world":       sg("world",       f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MC}"),
    "and":         sg("and",         f"<hamfinger2345/>{EU}<hampalmu/>{L}{B}{MI}"),
    "but":         sg("but",         f"<hamflathand/>{EU}<hampalml/>{L}{B}{MS}"),
    "not":         sg("not",         f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MS}"),
    "very":        sg("very",        f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MOL}"),
    "with":        sg("with",        f"<hamfinger2345/>{EU}<hampalml/>{L}{B}{MI}"),
    "without":     sg("without",     f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MS}"),
    "could":       sg("could",       f"<hamfist/>{EU}<hampalml/>{L}{B}{MO}"),
    "would":       sg("would",       f"<hamfist/>{EU}<hampalmdl/>{L}{B}{MO}"),
    "should":      sg("should",      f"<hamfist/>{EU}<hampalmu/>{L}{B}{MO}"),
    "will":        sg("will",        f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MO}"),
    "their":       sg("their",       f"<hamfinger2345/>{EU}<hampalml/>{L}{MO}"),
    "his":         sg("his",         f"<hamfinger2/>{EU}<hampalml/>{L}{MO}"),
    "her":         sg("her",         f"<hamfinger2/>{ED}<hampalml/>{L}{MO}"),
    "maybe":       sg("maybe",       f"<hamfinger2/>{EU}<hampalml/>{L}{B}{MS}"),
    "perhaps":     sg("perhaps",     f"<hamfinger2/>{EU}<hampalmdl/>{L}{MO}"),
    "despite":     sg("despite",     f"<hamflathand/>{EU}<hampalml/>{L}{B}{MS}"),
    "beyond":      sg("beyond",      f"<hamflathand/>{EU}<hampalml/>{L}{B}{MOL}"),
    "amidst":      sg("amidst",      f"<hamflathand/>{EU}<hampalml/>{L}{B}{MI}"),
    "above":       sg("above",       f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MU}"),
    "below":       sg("below",       f"<hamflathand/>{ED}<hampalmd/>{L}{B}{MD}"),
    "around":      sg("around",      f"<hamflathand/>{EU}<hampalml/>{L}{B}{MC}"),
    "through":     sg("through",     f"<hamflathand/>{EU}<hampalml/>{L}{MI}"),
    "across":      sg("across",      f"<hamflathand/>{EU}<hampalmu/>{L}{B}{MO}"),
    "under":       sg("under",       f"<hamflathand/>{ED}<hampalmd/>{L}{MD}"),
    "over":        sg("over",        f"<hamflathand/>{EU}<hampalmu/>{L}{MU}"),
    "up":          sg("up",          f"<hamflathand/>{EU}<hampalmu/>{L}{MUL}"),
    "down":        sg("down",        f"<hamflathand/>{ED}<hampalmd/>{L}{MDL}"),
    "still":       sg("still",       f"<hamflathand/>{EU}<hampalml/>{L}{B}{MN}"),
    "even":        sg("even",        f"<hamflathand/>{EU}<hampalmu/>{L}{MN}"),
    "like":        sg("like",        f"<hamfinger2/><hamthumboutmod/>{EU}<hampalml/>{L}{B}{MO}"),
    "also":        sg("also",        f"<hamflathand/>{EU}<hampalml/>{L}{B}{MO}"),
    "our":         sg("our",         f"<hamflathand/>{EU}<hampalml/>{L}{B}{MC}"),
    "your":        sg("your",        f"<hamflathand/>{EU}<hampalmu/>{L}{MO}"),
    "himself":     sg("himself",     f"<hamfinger2/>{EU}<hampalml/>{L}{MI}"),
    "herself":     sg("herself",     f"<hamfinger2/>{ED}<hampalml/>{L}{MI}"),
}

# Hash-deterministic fallback for unknown words
_SHAPES = ["<hamflathand/>","<hamfist/>","<hamfinger2/>","<hamfinger23/>",
           "<hamfinger234/>","<hamfinger2345/>","<hamfinger25/>","<hamfinger5/>"]
_EXTS   = [EU, ED, EO]
_PALMS  = ["<hampalml/>","<hampalmu/>","<hampalmd/>","<hampalmdl/>"]
_MOVES  = [MO,MOL,MU,MUL,MD,MDL,MI,MIL,MR,MRU,MC,MS,MN,MF,MRT]

def djb2(s):
    h = 5381
    for c in s:
        h = ((h << 5) + h) ^ ord(c)
    return h & 0xFFFFFFFF

def auto_hns(word):
    h = djb2(word)
    sh = _SHAPES[h % len(_SHAPES)]
    ex = _EXTS[(h >> 5) % len(_EXTS)]
    pa = _PALMS[(h >> 8) % len(_PALMS)]
    mv = _MOVES[(h >> 12) % len(_MOVES)]
    bt = B if (h & 0x100) else ""
    body = f"{sh}{ex}{pa}{L}{bt}{mv}"
    return sg(word, body)

# Write English words
for word, content in WORDS.items():
    (OUT / f"{word}.sigml").write_text(content, encoding="utf-8")

# Write Urdu/Arabic existing story words using auto_hns
import re
URDU_TEXT = """لاہور کے مضافات میں ان کے سادہ گھر کے صحن میں عائشہ کراس لگا کر بیٹھی تھی آسمان دھندلا تھا اور ہوا خاموش اسے ابھی خبر ملی تھی کہ اس کے والد گزر گئے ہیں یہ خبر کسی تیز چھری کی طرح دل میں اتر گئی گھر پہلے سے ہی مالی مشکلات سے جوجھ رہا تھا اور اب زکوٰۃ کی ادائیگی کا وقت بھی قریب تھا عائشہ نے اپنی ماں کی تصویر کے سامنے جھک کر دعا مانگی اور آنکھوں میں آنسو چھپانے کی کوشش کی آج عید الفطر تھی وہ تہوار جو ہمیشہ خوشی اور ہنسی سے بھرپور ہوتا تھا لیکن آج صبح کی خاموشی بہت بھاری تھی بازار کی دکانیں بند تھیں گھر میں زیبائش نہیں تھی اور دادی کا پسندیدہ چنی کلائی پر لپٹا ہوا ایک تعویذ بن گیا تھا عائشہ کو اپنے چچا یاد آئے جو ہمیشہ لوگوں کی مدد کرتے تھے ان کی سخاوت مشہور تھی مگر اس سخاوت کے پیچھے کتنی قربانی تھی یہ عائشہ کو آج پتہ چلا شام کو عائشہ کے شوہر شوکت نے کہا کہ چاہے حالات کچھ بھی ہوں ہم ایک دوسرے کے ساتھ ہیں سب نے مل کر کھانا پکایا پرانی یادیں تازہ کیں اور اس مجمع میں عائشہ کی ہنسی اتنی بلند ہوئی کہ اس کی آنکھوں سے آنسو بہ نکلے کمرہ خوشی سے بھر گیا بچے باہر کھیلنے چلے گئے اور عائشہ نے محسوس کیا کہ مادی چیزیں کبھی اس خلا کو نہیں بھر سکتیں جو کسی عزیز کے جانے سے پیدا ہوتا ہے رات کو جب سورج ڈھل گیا اور آسمان نارنجی اور بنفشی رنگ میں رنگ گیا عائشہ نے اپنے شوہر سے کہا شوکت مجھے لگتا ہے امید باقی ہے محبت اور رشتے کبھی مادی ضروریات سے بڑے ہوتے ہیں اور شاید یہی وہ سکون ہے جو دنیا کی کوئی چیز نہیں دے سکتی صرف اپنوں کی یاد اور ایک دوسرے کا ساتھ"""

tokens = re.split(r'[\s\u060C\u061B\u061F\u06D4،؟۔\-"\'.,;:!?()\[\]/]+', URDU_TEXT)
urdu_words = set(t.strip() for t in tokens if t.strip() and len(t.strip()) >= 2)

for word in urdu_words:
    (OUT / f"{word}.sigml").write_text(auto_hns(word), encoding="utf-8")

total = len(WORDS) + len(urdu_words)
print(f"✅ Generated {len(WORDS)} English + {len(urdu_words)} Urdu = {total} HamNoSys sigml files")
print(f"\nSample (quiet.sigml):")
print((OUT / "quiet.sigml").read_text(encoding="utf-8"))
