# What the game needs of each sound; read by score.py and build.py. The words themselves are in prompts.mjs.
import json, subprocess, pathlib
HERE = pathlib.Path(__file__).resolve().parent; RAW = HERE / 'raw'; TAKES = RAW / 'takes'; OUT = HERE.parents[1] / 'assets' / 'sfx'
def prompts():
    p = subprocess.run(['node', '--input-type=module', '-e', f"import {{ SFX, MUSIC }} from '{(HERE / 'prompts.mjs').as_uri()}'; console.log(JSON.stringify([...SFX, ...MUSIC]))"], capture_output=True, text=True, encoding='utf8')
    if p.returncode: raise SystemExit(p.stderr)
    return {x['name']: x for x in json.loads(p.stdout)}

# How long a sound may take to reach its hit, in seconds.
NOW = .012   # the thing has just happened: a blow lands, a string snaps, a foot comes down
SOON = .07   # a whoosh that leaves the hand
CAST = .16   # heard at 'castfx', and the ability itself goes off .16 s later
LEAD = {n: t for t, names in {
    NOW: 'maul_hit bow_shot arrow_hit ember_hit tide_hit dagger_hit spark_shot spark_hit bolt_throw bolt_hit hit_flesh hit_armor hit_crit creep_sword_a creep_sword_b creep_magic siege_hit boss_slam tower_shot tower_hit fireball_hit fire_pillar meteor_hit worldbreaker ground_shell thunderbolt storm_strike leap_land learn denied press touch hero_kill ally_death fever step_grass_1 step_grass_2 step_grass_3 step_grass_4 step_stone_1 step_stone_2 step_stone_3 step_water_1 step_water_2',
    SOON: 'ember_shot tide_shot slash_a slash_b dagger_throw stoneskin flicker bubble blink_out blink_in sky_chain rune gold buy thorn_note knife_fan arrive final_cut',
    CAST: 'maul_swing fireball shockwave piercing_shot undertow sparkler boar_attack brute_attack tumble eagle_leap siege_fire level_up bull_rush quickdraw mend high_c tower_fall creep_death_a creep_death_b dagger_draw grand_finale crescendo boss_roar war_horn self_death shadowstep veil'}.items() for n in names.split()}
# Sounds that are heard all the time keep three takes; the player picks one at random.
MANY = set('maul_swing maul_hit bow_shot arrow_hit ember_shot ember_hit tide_shot tide_hit slash_a slash_b dagger_throw dagger_hit spark_shot spark_hit bolt_throw bolt_hit hit_flesh hit_armor hit_crit creep_sword_a creep_sword_b creep_magic creep_death_a creep_death_b tower_shot tower_hit'.split())
# These are made of several things happening, so several peaks are right. Everything else must be one event.
SEVERAL = set('creep_death_a creep_death_b siege_fire siege_hit boss_death boss_slam tower_fall heart_fall shockwave bull_rush stoneskin worldbreaker piercing_shot tumble quickdraw arrow_rain fireball_hit fire_pillar meteor_hit mend undertow shadowstep knife_fan final_cut high_c crescendo sparkler ground_shell grand_finale sky_chain thunderbolt eagle_leap storm_call storm_strike gold buy level_up rune respawn self_death tower_shot dagger_draw boar_attack brute_attack fuse flicker'.split())
# These grow until the moment they announce, and the game cuts them off there: ending at full strength is right.
UNTIL = {'meteor_call', 'storm_call', 'fuse', 'recall'}
LOOPS = ['monsoon', 'amb_forest', 'amb_river', 'amb_dusk', 'amb_fountain', 'music_menu', 'music_battle', 'music_peril']
# Small sounds lose everything under this many Hz (the rest lose what is under 35): a boom under every footstep and dagger turns a fight to mud, and the headset's own speakers cannot play it anyway.
LOW = {n: hz for hz, names in {
    110: 'press touch gold buy dagger_draw slash_a slash_b step_stone_1 step_stone_2 step_stone_3 step_water_1 step_water_2',
    80: 'dagger_throw dagger_hit spark_shot spark_hit ember_shot ember_hit tide_shot tide_hit bow_shot arrow_hit hit_armor creep_sword_a creep_sword_b creep_magic creep_death_a creep_death_b step_grass_1 step_grass_2 step_grass_3 step_grass_4 knife_fan quickdraw tumble learn fuse fever blink_in blink_out bubble mend thorn_note veil',
    55: 'hit_flesh hit_crit maul_swing bolt_throw bolt_hit tower_hit denied stoneskin shadowstep flicker leap_land sky_chain rune arrive level_up'}.items() for n in names.split()}
# The longest a sound may last, in seconds, where the game sets it (otherwise a good half longer than asked for).
KEEP = {'fuse': .62}
