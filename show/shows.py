"""v3 shows: cues only on real musical events (music time from first note)."""
import json
from xmas2 import *
import nutrocker2 as n2
import parade as pd
import cancan as cc
import intro as it
import fancy as fl
import rockin as rk
import mchh as mc
import grinch as gr
import sleigh as sl
import holly as hj

X = {
    'X01': ('Blizzard', frames(sc_ice_storm), 0.5),
    'X02': ('Christmas lights chase', frames(sc_light_string), 1),
    'X03': ('Santa ho ho ho', frames(sc_santa_ho), 1),
    'X04': ("Rudolph's nose", frames(sc_rudolph), 1),
    'X05': ('Snowflakes burst', frames(sc_snowflakes), 1),
    'X06': ('Candy cane spiral', frames(sc_candy_spiral), 0.5),
    'X07': ("Santa's sleigh", frames(sc_sleigh), 1),
    'X08': ('Flash hits', frames(sc_flash_hits), 0.5),
    'X09': ('Tree lights pop on', frames(sc_lights_pop), 1),
    'X10': ('Gingerbread dance', frames(sc_gingerbread), 1),
    'X11': ('Presents down the chimney', frames(sc_chimney), 1),
    'X12': ('Snowy tree', frames(sc_snowy_tree), 2),
    'X13': ('Jingle bells', frames(sc_bells), 1),
    'X14': ('Stockings', frames(sc_stockings), 1),
    'X15': ('Bouncing ornaments', frames(sc_ornaments_bounce), 1),
    'X16': ('Tree explosion', frames(sc_tree_explosion), 1),
    'X17': ('Fireworks finale', frames(sc_fireworks_big), 0.5),
    'X18': ('Gentle snow', frames(sc_gentle_snow), 2),
    'X19': ('Snowman', frames(sc_snowman), 2),
    'X20': ('Tree slowly lights', frames(sc_tree_build_once), [1.44] * 9 + [4.0]),
    'X21': ('Wreath builds', frames(sc_wreath_build), [4.45] + [1.05] * 7 + [1.4, 3.0]),
    'X22': ('Star rises', frames(sc_star_rises_once), [0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 3.0]),
    'X23': ('Reindeer fly', frames(sc_reindeer_fly), 0.5),
    'X24': ('Red and green whirl', frames(sc_whirl), 0.5),
    'X25': ('Presents bounce', frames(sc_presents_bounce), 1),
    'X26': ('Candy cane spiral fast', frames(sc_candy_spiral), 0.25),
    'X27': ('Christmas icons pop', frames(sc_icons_pop), 1),
    'X28': ("Santa's sleigh in snow", frames(lambda t: sc_sleigh(t, flakes=40)), 1),
    # One-shot scenes: the third field is a list of per-frame durations in SECONDS (sized to the cue's segment + a
    # held last frame), not beats, so they build across the whole segment instead of looping.
    'X29': ('Spiral and peppermints build', [sc_spiral_peppermints(i) for i in range(SP_BLOCKS * SP_RUN)], SP_SECS),
    'X30': ('Tree lights go out', frames(sc_tree_lights_out), [0.6] + [0.5] * 8 + [4.0]),
}
N = {
    'N01': ('Christmas Eve tree', frames(sc_tree_twinkle), 2),
    'N02': ('Magic tree grows', frames(sc_tree_grows), 1),
    'N03': ('Nut crack', n2.nut_crack(), 1),
    'N04': ('Deal with it', n2.deal_with_it(), 1),
    'N05': ('Shades head bob', n2.head_bob(), 1),
    'N06': ('Boogie piano', frames(sc_piano_boogie), 1),
    'N07': ('Candy cane flash', frames(sc_candy_flash), 1),
    'N08': ('Toy soldiers march', frames(sc_soldiers), 1),
    'N09': ('Nutcracker guitar', n2.guitar_moment(), 1),
    'N10': ('Sugar plum sparkle', frames(sc_sugar_plum), 1),
    'N11': ('Present unwrap', frames(sc_present_unwrap), 1),
    'N12': ('Mouse King', frames(sc_mice), 1),
    'N13': ('Guitar shred', frames(sc_guitar_shred), 1),
    'N16': ('Land of Sweets', frames(sc_sweets), 1),
    'N18': ('Nutcracker at piano', frames(sc_nutcracker_piano), 1),
    'N19': ('Grand finale', frames(sc_grand_finale), 1),
}
# Deck the Halls (Mannheim Steamroller): Electrical Parade floats. Beat 0.3715 s (161.5 BPM).
P = {
    'P01': ('Parade lights on', frames(pd.sc_parade_lights_on), [0.79] * 9 + [3.0]),  # spans first beat -> bass entry
    'P02': ('Christmas train', frames(pd.sc_train), 1),
    'P03': ('Tree float', frames(pd.sc_tree_float), 1),
    'P04': ('Toy soldiers in lights', frames(pd.sc_soldiers_lit), 1),
    'P05': ('Snowman float', frames(pd.sc_snowman_float), 1),
    'P06': ('Bells float', frames(pd.sc_bells_float), 1),
    'P07': ('Gingerbread house float', frames(pd.sc_gingerbread_house), 1),
    'P08': ('Sea serpent', frames(pd.sc_sea_serpent), 0.5),
    'P09': ('Sleigh float', frames(pd.sc_sleigh_float), 1),
    'P10': ('Carousel', frames(pd.sc_carousel), 1),
    'P11': ('Presents float', frames(pd.sc_presents_float), 1),
    'P12': ('Reindeer in lights', frames(pd.sc_reindeer_lit), 1),
    'P13': ('Star float', frames(pd.sc_star_float), 1),
    'P14': ('Parade finale', frames(pd.sc_parade_finale), 0.5),
    'P15': ('Merry Christmas finale', [pd.sc_merry_christmas(t) for t in range(6)], 2),
}
# Christmas Can-Can (Straight No Chaser). Beat 0.395 s (152 BPM). K09 frame times follow the sung words.
K = {
    'K01': ('Harmony notes', frames(cc.sc_harmony_notes), 2),
    'K02': ('Christmas cheer', frames(cc.sc_christmas_cheer), 1),
    'K03': ('Shopping bags', frames(cc.sc_shopping_bags), 1),
    'K04': ('Radio on repeat', frames(cc.sc_radio_repeat), 1),
    'K05': ('October trees', frames(cc.sc_october_trees), 1),
    'K06': ('Mall rush', frames(cc.sc_mall_rush), 1),
    'K07': ('Eggnog cheers', frames(cc.sc_eggnog), 1),
    'K08': ('Kick line', [cc.sc_kick_line(t) for t in range(15)], 1),   # one guy walks off from frame 11
    'K09': ('Tree lights presents', [cc.sc_all_you_need(t) for t in range(7)], [1.53, 0.84, 0.8, 0.79, 0.42, 0.77, 3.0]),
    'K10': ('Christmas sweater', frames(cc.sc_ugly_sweater), 0.5),
    'K11': ('Kick line finale', frames(cc.sc_kick_line_finale), 0.5),
    'K12': ('Dreidel', frames(cc.sc_dreidel), 0.5),
    'K13': ('Singers', frames(cc.sc_singers), 1),
    'K14': ('Menorah lighting', frames(cc.sc_menorah_lighting), [0.4] + [0.6] * 8 + [2.0]),
    'K15': ('Holiday trio', frames(cc.sc_holiday_trio), 2),
    'K16': ('Fa la la coast to coast', [cc.falala_maine_wonderful(i) for i in range(len(cc.FALALA_SECS))], cc.FALALA_SECS),
    'K17': ('Takeout', [cc.sc_takeout(t) for t in range(2)], 1),
    'K18': ('Fa la la then curtain', [cc.falala_curtain(i) for i in range(17)], cc.FALALA_CURTAIN_SECS),
}
# Opening pageant for the full show, timed to the announcer intro (data/intro.m4a)
I = {'I01': ('Light show opening', [it.intro_frame(i) for i in range(it.INTRO_FRAMES)], it.INTRO_SECS)}
# Fancy Like Christmas (Walker Hayes); bpf in half-beats of 0.3715 s (161.5 bpm grid)
L = {
    'L01': ('Bouncing lights', frames(fl.sc_bounce_lights), 1),
    'L02': ('Fancy like Xmas words', [fl.sc_fancy_words(t) for t in range(6)], 2),
    'L03': ('Jingle bells swing', frames(fl.sc_bells), 1),
    'L04': ('Santa laughs', frames(fl.sc_santa_laugh), 1),
    'L05': ('Mistletoe hearts', frames(fl.sc_mistletoe), 1),
    'L06': ('Christmas diva karaoke', frames(fl.sc_diva), 1),
    'L07': ('Peppermint mocha', frames(fl.sc_coffee), 1),
    'L08': ('Fancy like Christmas', [fl.fancy_chorus(i) for i in range(len(fl.FANCY_CHORUS_SECS))], fl.FANCY_CHORUS_SECS),
    'L09': ('Tree and nutcracker', frames(fl.sc_tree_nutcracker), 1),
    'L10': ('Candy cane', frames(fl.sc_candy_cane), 1),
    'L11': ('Birthday cake', frames(fl.sc_birthday_cake), 1),
    'L12': ('Blow-up snowman', [fl.blowup(i) for i in range(len(fl.BLOWUP_SECS))], fl.BLOWUP_SECS),
    'L13': ('Apple, bee, gift card', [fl.apple_bee_card(i) for i in range(len(fl.APPLE_BEE_SECS))], fl.APPLE_BEE_SECS),
    'L14': ('Naughty', frames(fl.sc_naughty), 1),
    'L15': ('Dance bars', frames(fl.sc_dance_bars), 1),
    'L16': ('Matching jammies', frames(fl.sc_jammies), 1),
    'L17': ('Movie night house', frames(fl.sc_movie_house), 1),
    'L18': ('New phone', [fl.phone_drop(i) for i in range(len(fl.PHONE_SECS))], fl.PHONE_SECS),
    'L19': ('Traffic', frames(fl.sc_traffic), 1),
    'L20': ('Office windows', frames(fl.sc_office), 1),
    'L21': ('Delivery boxes', [fl.boxes(i) for i in range(len(fl.BOXES_SECS))], fl.BOXES_SECS),
    'L22': ('Lamp on', [fl.lamp(i) for i in range(len(fl.LAMP_SECS))], fl.LAMP_SECS),
    'L23': ('Lights trip the breaker', [fl.breaker(i) for i in range(len(fl.BREAKER_SECS))], fl.BREAKER_SECS),
    'L24': ('Kissing Santa', frames(fl.sc_kiss_santa), 1),
    'L25': ('Ooh build', [fl.sc_sweep_up(t) for t in range(6)], 1),
    'L26': ('Fancy finale', [fl.finale(i) for i in range(len(fl.FINALE_SECS))], fl.FINALE_SECS),
}
# Rockin' Around the Christmas Tree (Brenda Lee); bpf in beats of 0.418 s (143.5 bpm)
B = {
    'B01': ('Jukebox', frames(rk.sc_jukebox), 1),
    'B02': ('Rocking tree', frames(rk.sc_rocking_tree), 1),
    'B03': ('Mistletoe couple', frames(rk.sc_mistletoe_couple), 1),
    'B04': ('Pumpkin pie', frames(rk.sc_pumpkin_pie), 1),
    'B05': ('Carolers', frames(rk.sc_carolers), 1),
    'B06': ('Heart grows three sizes', [rk.growing_heart(i) for i in range(len(rk.HEART_SECS))], rk.HEART_SECS),
    'B07': ('Voices singing', frames(rk.sc_voices), 1),
    'B08': ('Holly', frames(rk.sc_holly), 1),
    'B09': ('Happy holiday', [rk.sc_happy_holiday(t) for t in range(4)], 2),
    'B10': ('Twist dancers', frames(rk.sc_twist), 1),
    'B11': ('Spinning record', frames(rk.sc_record), 0.5),
    'B12': ('Sax solo', frames(rk.sc_sax), 1),
    'B13': ('Rockin finale', [rk.finale(i) for i in range(len(rk.FINALE_SECS))], rk.FINALE_SECS),
}
# Merry Christmas, Happy Holidays (NSYNC); bpf in beats of 0.5805 s (103.4 bpm)
M = {
    'M01': ('Stars twinkle on', frames(mc.sc_intro_twinkle), 1),
    'M02': ('Hook words', [mc.sc_hook_words(t) for t in range(8)], 2),
    'M03': ('Night sky', frames(mc.sc_night_sky), 1),
    'M04': ('Kids jumping', frames(mc.sc_kids), 1),
    'M05': ('Tree and gifts', frames(mc.sc_tree_gifts), 1),
    'M06': ('Floor to ceiling', frames(mc.sc_floor_ceiling), 1),
    'M07': ('Xmas time is here', [mc.sc_time_words(t) for t in range(4)], 1),
    'M08': ('Star sends love', [mc.star_sends_love(i) for i in range(len(mc.STAR_LOVE_SECS))], mc.STAR_LOVE_SECS),
    'M09': ('School bus', frames(mc.sc_school_bus), 0.5),
    'M10': ('Love in the air', frames(mc.sc_love_air), 0.5),
    'M11': ('Globe', frames(mc.sc_globe), 1),
    'M12': ('Chant flashes', [mc.sc_chant(t) for t in range(8)], 1),
    'M13': ('Hook finale', [mc.finale(i) for i in range(len(mc.FINALE_SECS))], mc.FINALE_SECS),
    'M15': ('Snow day, kids playing', frames(mc.sc_snow_play), 1),
    'M16': ('Boy band dancing', frames(mc.sc_boy_band), 1),
    'M14': ('Intro hook, word by word', [mc.intro_word(i) for i in range(len(mc.INTRO_WORDS))], mc.INTRO_WORD_SECS),
}
# You're a Mean One (Thurl Ravenscroft); bpf in beats of 0.5573 s (107.7 bpm)
G = {
    'G01': ('MR GRINCH (refrain)', [gr.mr_flash(t) for t in range(10)], 0.5),
    'G02': ('Snowy village, sneaky figure', frames(gr.sc_village4), 1),
    'G03': ('MEAN ONE', [gr.words_scene(['MEAN', 'ONE'])(t) for t in range(2)], 1),
    'G04': ('Green figure sneaks across', [gr.sneak_across(i) for i in range(len(gr.SNEAK_SECS))], gr.SNEAK_SECS),
    'G05': ('Cacti', frames(gr.sc_cacti), 1),
    'G06': ('Eel', frames(gr.sc_eel2), 1),
    'G07': ('Bad banana', frames(gr.sc_banana2), 1),
    'G08': ('Monster teeth', frames(gr.sc_teeth), 0.5),
    'G09': ('Empty heart', frames(gr.sc_empty_heart), 1),
    'G10': ('Spiders', frames(gr.sc_spiders), 1),
    'G11': ('Storm cloud', frames(gr.sc_storm), 1),
    'G12': ('Long pole', frames(gr.sc_pole), 0.5),
    'G13': ('VILE ONE', [gr.words_scene(['VILE', 'ONE'])(t) for t in range(2)], 1),
    'G14': ('Termites in the teeth', frames(gr.sc_termites4), 1),
    'G15': ('Seasick crocodile', frames(gr.sc_croc3), 1),
    'G16': ('FOUL ONE', [gr.words_scene(['FOUL', 'ONE'])(t) for t in range(2)], 1),
    'G17': ('Skunk', frames(gr.sc_skunk), 1),
    'G18': ('Unwashed socks', frames(gr.sc_socks), 1),
    'G19': ('Gunk', frames(gr.sc_gunk), 1),
    'G20': ('The scroll', frames(gr.sc_scroll), 1),
    'G21': ('STINK STANK STUNK', [gr.stink_word(i) for i in range(len(gr.STINK_SECS))], gr.STINK_SECS),
    'G22': ('ROTTER', [gr.words_scene(['ROTTER'])(t) for t in range(2)], 1),
    'G23': ('Rotten apple', frames(gr.sc_rotten_apple), 1),
    'G24': ('Moldy tomato', frames(gr.sc_tomato2), 1),
    'G25': ('Dump heap', frames(gr.sc_dump2), 1),
    'G26': ('Tangled knots', frames(gr.sc_knots), 1),
    'G27': ('Queasy face', frames(gr.sc_queasy2), 1),
    'G28': ('Sneaking over the rooftops', [gr.rooftops3(i) for i in range(len(gr.ROOF_SECS))], gr.ROOF_SECS),
    'G29': ('Hoagie', frames(gr.sc_hoagie), 1),
    'G30': ('Poison bottles', frames(gr.sc_poison3), 1),
    'G34': ('Windows go out one by one', [gr.lights_out(i) for i in range(len(gr.LIGHTS_OUT_SECS))], gr.LIGHTS_OUT_SECS),
    'G33': ('Village lights up, heart grows, fade', [gr.finale_village(i) for i in range(len(gr.FINALE_SECS))], gr.FINALE_SECS),
    'G32': ('Eyes in the dark', [gr.sly_eyes(i) for i in range(len(gr.EYES_SECS))], gr.EYES_SECS),
    'G31': ('Sneaks away into the dark', [gr.walk_away(i) for i in range(len(gr.WALK_AWAY_SECS))], gr.WALK_AWAY_SECS),
}
# Sleigh Ride (The Ronettes); bpf in beats of 0.6502 s (92.3 bpm)
R = {
    'R01': ('Horse and sleigh crossing', [sl.sleigh_cross(16)(i) for i in range(16)], 0.5),
    'R02': ('Sleigh bells', frames(sl.sc_sleigh_bells), 0.5),
    'R03': ('Friends waving, YOO HOO', [sl.yoo_hoo(i) for i in range(len(sl.YOO_SECS))], sl.YOO_SECS),
    'R04': ('Together with you', frames(sl.sc_together2), 0.5),
    'R05': ('Giddy-up gallop', [sl.sc_giddyup(t) for t in range(9)], 0.5),
    'R06': ('Holding hands', frames(sl.sc_holding_hands), 0.5),
    'R07': ('Gliding along with a song', [sl.sc_gliding2(i) for i in range(13)] + [sl.sc_gliding2(12)], [0.33] * 13 + [3.0]),
    'R08': ('Cozy fireplace', frames(sl.sc_fireplace2), 0.5),
    'R09': ('Two birds of a feather', frames(sl.sc_two_birds3), 1),
    'R10': ('The road before us', frames(sl.sc_road), 0.5),
    'R11': ('Sleigh rides off, MERRY CHRISTMAS', [sl.finale3(i) for i in range(len(sl.FINALE2_SECS))], sl.FINALE2_SECS),
    'R12': ('Icons + RING A LING', sl.ring_icons(frames(sc_icons_pop)), 0.5),
}
# A Holly Jolly Christmas (Burl Ives); bpf in beats of 0.418 s
H = {
    'H01': ('Holly jolly words', [hj.holly_words(i) for i in range(len(hj.HOLLY_WORD_SECS))], hj.HOLLY_WORD_SECS),
    'H02': ('Walk down the street', frames(hj.sc_street), 1),
    'H03': ('Kiss her once', frames(hj.sc_kiss), 1),
    'H04': ('In case you didn\'t hear', frames(hj.sc_megaphone), 1),
    'H05': ('Wreath finale', [hj.finale3(i) for i in range(len(hj.FINALE3_SECS))], hj.FINALE3_SECS),
    'H06': ('Friends waving (big)', frames(hj.sc_wavers), 0.5),
    'H07': ('Big mistletoe', frames(hj.sc_big_mistletoe2), 1),
    'H08': ('KISSHERONCEFORME', hj.KISS2[0], hj.KISS2[1]),
    'H09': ('INCASEYOUDIDNTHEAR', hj.HEAR2[0], hj.HEAR2[1]),
    'H10': ('Rocking tree, OH BY GOLLY', hj.GOLLY_A[0], hj.GOLLY_A[1]),
    'H11': ('Rocking tree, OH BY GOLLY (2)', hj.GOLLY_B[0], hj.GOLLY_B[1]),
}
ALL = {**N, **X, **P, **K, **I, **L, **B, **M, **G, **R, **H}

NUT_CUES = [(0.0, 'N01'), (2.8, 'N08'), (7.3, 'N02'), (13.6, 'N03'), (18.6, 'N04'), (24.4, 'N05'),
            (36.7, 'N06'), (47.3, 'X15'), (58.1, 'N07'), (66.7, 'N16'), (81.7, 'N12'), (86.3, 'N18'),
            (110.5, 'N07'), (113.7, 'N10'), (118.9, 'X12'), (132.9, 'N11'), (149.9, 'N06'), (154.5, 'X13'),
            (164.9, 'N05'), (183.3, 'N08'), (191.7, 'N18'), (202.1, 'X15'), (224.7, 'N03'), (227.9, 'N13'),
            ('+8bars', 'N19')]
WIZ_CUES = [(0.0, 'X01'), (6.3, 'X02'), (12.8, 'X03'), (19.3, 'X04'), (25.7, 'X05'), (29.0, 'X06'),
            (37.0, 'X07'), (43.5, 'X08'), (50.0, 'X09'), (56.9, 'X10'), (71.0, 'X08'), (74.2, 'X11'),
            (82.3, 'X03'), (88.8, 'X12'), (98.5, 'X13'), (111.1, 'X07'), (126.0, 'X08'), (129.3, 'X04'),
            (137.3, 'X14'), (143.8, 'X05'), (147.0, 'X16'), (159.6, 'X15'), (172.5, 'X17')]
RUS_CUES = [(0.0, 'X18'), (19.3, 'X19'), (33.2, 'X20'), (47.7, 'X21'), (61.6, 'X14'), (72.2, 'X22'),
            (75.3, 'X23'), (89.6, 'X10'), (98.9, 'X24'), (113.0, 'X13'), (127.2, 'X03'), (139.2, 'X06'),
            (153.4, 'X25'), (167.6, 'X10'), (181.0, 'X08'), (184.4, 'X07'), (191.3, 'X15'), (197.1, 'X12'),
            (209.2, 'X18'), (216.8, 'X16'), (231.0, 'X23'), (245.1, 'X24'), (256.3, 'X17')]

SHOWS = {
    'nutrocker': dict(title='Nutrocker', song='nutrocker', cues=NUT_CUES, bar=1.30),
    'wizards': dict(title='Wizards in Winter (Santa show)', song='wizards_in_winter', cues=WIZ_CUES, bar=4 * 0.395),
    'madrussian': dict(title="A Mad Russian's Christmas (Christmas Eve show)", song='mad_russian', cues=RUS_CUES, bar=4 * 0.441),
    'deck': dict(title='Deck the Halls (parade)', song='deck_the_halls_mannheim', cues=[], bar=4 * 0.3715),
    'cancan': dict(title='Christmas Can-Can', song='christmas_can-can', cues=[], bar=4 * 0.395),
    'fancy': dict(title='Fancy Like Christmas', song='fancy_like', cues=[], bar=8 * 0.3715),
    'rockin': dict(title="Rockin' Around the Christmas Tree", song='rockin_around', cues=[], bar=4 * 0.418),
    'mchh': dict(title='Merry Christmas, Happy Holidays', song='mchh', cues=[], bar=4 * 0.5805),
    'grinch': dict(title="You're a Mean One", song='grinch', cues=[], bar=4 * 0.5573),
    'sleigh': dict(title='Sleigh Ride', song='sleigh', cues=[], bar=4 * 0.6502),
    'holly': dict(title='A Holly Jolly Christmas', song='holly', cues=[], bar=4 * 0.418),
}


def scenes_for(key):
    codes = []
    for _, c in resolved_cues(key):
        if c not in codes:
            codes.append(c)
    return {c: ALL[c] for c in sorted(codes)}


BEAT = {'nutrocker': 0.325, 'wizards': 0.395, 'madrussian': 0.441, 'deck': 0.3715, 'cancan': 0.395, 'fancy': 0.3715, 'rockin': 0.418, 'mchh': 0.5805, 'grinch': 0.5573, 'sleigh': 0.6502, 'holly': 0.418}



def frame_secs(code):
    """Per-frame durations in seconds as the uploaded GIF plays them."""
    name, frs, bpf = ALL[code]
    if isinstance(bpf, list):
        return list(bpf)
    beat = {'N': BEAT['nutrocker'], 'P': BEAT['deck'], 'K': BEAT['cancan'], 'L': BEAT['fancy'], 'B': BEAT['rockin'], 'M': BEAT['mchh'], 'G': BEAT['grinch'], 'R': BEAT['sleigh'], 'H': BEAT['holly']}.get(code[0], (0.395 + 0.441) / 2)  # X: avg
    return [beat * bpf] * len(frs)


def resolved_cues(key):
    import os
    p = os.path.join(os.path.dirname(__file__), '..', 'data', 'final_cues.json')
    return [(float(t), c) for t, c in json.load(open(p))[key]]
