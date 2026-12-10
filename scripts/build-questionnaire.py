#!/usr/bin/env python3
"""Generates wybe-html/questionnaire.html from one question spec, so every
field uses the same markup. Re-run after editing the spec."""
import html, re, sys

SITE = sys.argv[1]
src = open(SITE + '/plan-beginner.html', encoding='utf-8').read()

# Reuse the live page's head scripts, header and footer verbatim so the page
# carries the same analytics, consent, nav and footer as every other page.
head_top = src[:src.index('  <title>')]
css_links = re.search(r'  <link rel="preconnect" href="https://fonts.googleapis.com">.*?<link rel="stylesheet" href="/css/tailwind.css[^>]*>\n', src, re.S).group(0)
header = src[src.index('  <!-- CANONICAL HEADER'):src.index('  </header>') + len('  </header>\n')]
footer = src[src.index('  <!-- CANONICAL FOOTER'):src.index('  </footer>') + len('  </footer>\n')]
scripts = re.findall(r'  <script src="/js/(?:wybe-cursor|main|consent|track)\.js[^>]*></script>\n', src)

e = html.escape
INP = 'q-input'

def req(r): return '<span class="wybe-field-req" aria-hidden="true">*</span>' if r else ''
def opt(r): return '' if r else ' <span class="q-optional">(optional)</span>'

def text(name, label, r=True, ph='', typ='text', extra='', hint=''):
    return (f'<div class="q-field"><label for="q-{name}" class="wybe-label">{e(label)}{req(r)}{opt(r)}</label>'
            f'<input id="q-{name}" name="{name}" type="{typ}" class="{INP}" placeholder="{e(ph)}"{" required" if r else ""} {extra}>'
            + (f'<p class="q-hint">{hint}</p>' if hint else '') + '</div>')

def area(name, label, r=True, ph='', rows=3, hint=''):
    return (f'<div class="q-field q-full"><label for="q-{name}" class="wybe-label">{e(label)}{req(r)}{opt(r)}</label>'
            + (f'<p class="q-hint q-hint--top">{hint}</p>' if hint else '')
            + f'<textarea id="q-{name}" name="{name}" rows="{rows}" class="{INP}" placeholder="{e(ph)}"{" required" if r else ""}></textarea></div>')

def select(name, label, options, r=True, hint=''):
    o = '<option value="" disabled selected>Select one</option>' + ''.join(f'<option>{e(x)}</option>' for x in options)
    return (f'<div class="q-field"><label for="q-{name}" class="wybe-label">{e(label)}{req(r)}{opt(r)}</label>'
            f'<select id="q-{name}" name="{name}" class="{INP} q-select"{" required" if r else ""}>{o}</select>'
            + (f'<p class="q-hint">{hint}</p>' if hint else '') + '</div>')

def choice(name, label, options, multi=False, r=True, cols=1, hint='', none=None):
    """options: list of str or (value, description). `none` marks the option
    that clears the others in a multi-select."""
    t = 'checkbox' if multi else 'radio'
    items = []
    for i, o in enumerate(options):
        v, d = (o, '') if isinstance(o, str) else o
        attrs = ' required' if (r and not multi and i == 0) else ''
        if none and v == none: attrs += ' data-none'
        items.append(f'<label class="q-opt"><input type="{t}" name="{name}" value="{e(v)}"{attrs}>'
                     f'<span class="q-opt__box" aria-hidden="true"></span><span class="q-opt__text"><span class="q-opt__label">{e(v)}</span>'
                     + (f'<span class="q-opt__desc">{e(d)}</span>' if d else '') + '</span></label>')
    group_req = ' data-required-group' if (r and multi) else ''
    return (f'<fieldset class="q-field q-full"{group_req} data-label="{e(label)}"><legend class="wybe-label">{e(label)}{req(r)}{opt(r)}</legend>'
            + (f'<p class="q-hint q-hint--top">{hint}</p>' if hint else '')
            + f'<div class="q-opts q-opts--{cols}">' + ''.join(items) + '</div></fieldset>')

def yesno(n, name, q, note='', listit=False):
    out = (f'<fieldset class="q-yn" data-label="{e(q)}"><legend class="q-yn__q"><span class="q-yn__n">{n}</span><span>{q}'
           + (f'<span class="q-yn__note">{note}</span>' if note else '') + '</span></legend>'
           f'<div class="q-yn__a"><label class="q-opt q-opt--pill"><input type="radio" name="{name}" value="Yes" required data-flag><span class="q-opt__label">Yes</span></label>'
           f'<label class="q-opt q-opt--pill"><input type="radio" name="{name}" value="No"><span class="q-opt__label">No</span></label></div>')
    if listit:
        out += (f'<div class="q-yn__list" data-show-if="{name}=Yes"><label for="q-{name}_details" class="wybe-label">Please list them</label>'
                f'<textarea id="q-{name}_details" name="{name}_details" rows="2" class="{INP}"></textarea></div>')
    return out + '</fieldset>'

def reveal(cond, inner):
    return f'<div class="q-reveal q-full" data-show-if="{cond}"><div class="q-grid">{inner}</div></div>'

def part(n, title, intro, body):
    return (f'<div class="q-part" role="group" aria-labelledby="part-{n}"><p class="q-kicker">Part {n} of 7</p>'
            f'<h2 id="part-{n}" class="q-h2">{title}</h2><div class="q-rule"></div>'
            + (f'<p class="q-intro">{intro}</p>' if intro else '') + f'<div class="q-grid">{body}</div></div>')

TRAIN_LEN = ['Less than 3 months', '3 to 6 months', '6 to 12 months', '1 to 2 years', '2 to 5 years', 'More than 5 years']

p1 = part(1, 'About you', 'Use the same email address you paid with, so your answers can be matched to your order.', ''.join([
    text('name', 'Full name', ph='As you would like it on your programme', extra='autocomplete="name"'),
    text('email', 'Email', typ='email', ph='The email you paid with', extra='autocomplete="email"'),
    text('phone', 'Phone / WhatsApp', typ='tel', ph='+971 50 000 0000', extra='autocomplete="tel"'),
    text('country', 'Country of residence', ph='e.g. United Arab Emirates', extra='autocomplete="country-name"'),
    text('city', 'City', r=False, ph='e.g. Dubai', extra='autocomplete="address-level2"'),
    text('age', 'Age', typ='number', ph='e.g. 34', extra='min="18" max="100" inputmode="numeric"',
         hint='WYBE programmes are for adults aged 18 and over.'),
    select('sex', 'Sex', ['Male', 'Female'], hint='Used for calorie and body-composition estimates.'),
    select('programme', 'Programme purchased', ['Beginner (3 months)', 'Intermediate (6 months)', 'Advanced (12 months)']),
    text('height_cm', 'Height (cm)', typ='number', ph='e.g. 175', extra='min="120" max="230" step="0.1" inputmode="decimal"'),
    text('weight_kg', 'Weight (kg)', typ='number', ph='e.g. 82.5', extra='min="35" max="250" step="0.1" inputmode="decimal"'),
    text('waist_cm', 'Waist (cm)', r=False, typ='number', ph='At the navel, relaxed', extra='min="40" max="200" step="0.1" inputmode="decimal"'),
]))

CONDITIONS = [
    'Arthritis, osteoporosis or back problems',
    'Cancer, of any kind',
    'Heart or cardiovascular condition (including coronary artery disease, heart failure, diagnosed abnormal heart rhythm)',
    'High blood pressure',
    'Metabolic condition (type 1 diabetes, type 2 diabetes, pre-diabetes)',
    'Mental health condition or learning difficulty (including depression, anxiety disorder, eating disorder)',
    'Respiratory disease (including COPD, asthma, pulmonary high blood pressure)',
    'Spinal cord injury (including tetraplegia and paraplegia)',
    'Stroke, transient ischaemic attack (TIA) or other cerebrovascular event',
    'Pregnancy, or within twelve months of giving birth',
    'Surgery, a fracture or a significant injury in the last six months',
    'Any other medical condition not listed above, or two or more conditions together',
    'None of these',
]

p2 = part(2, 'Health screening',
    'The same questions as the WYBE Health Screening form. Answer honestly: a yes is not a refusal, it tells Mansoor what to plan around. '
    'This is a screening aid, not a medical assessment, and it does not replace advice from a qualified physician.', ''.join([
    '<div class="q-full q-yn-wrap"><div class="q-yn-head" aria-hidden="true"><span></span><span>Yes</span><span>No</span></div>',
    yesno(1, 'h1_heart_bp', 'Has a doctor ever told you that you have a <strong>heart condition</strong> or <strong>high blood pressure</strong>?'),
    yesno(2, 'h2_chest_pain', 'Do you feel <strong>pain in your chest</strong> at rest, during your normal daily activities, or when you are physically active?'),
    yesno(3, 'h3_dizziness', 'Do you lose your balance because of <strong>dizziness</strong>, or have you <strong>lost consciousness</strong> in the last twelve months?',
          'Answer no if the dizziness was caused by over-breathing, including during vigorous exercise.'),
    yesno(4, 'h4_other_condition', 'Have you ever been diagnosed with any <strong>other chronic medical condition</strong>, aside from heart disease or high blood pressure?', listit=True),
    yesno(5, 'h5_medication', 'Are you currently taking <strong>prescribed medication</strong> for a chronic medical condition?', listit=True),
    yesno(6, 'h6_bone_joint', 'Do you currently have, or have you had within the past twelve months, a <strong>bone, joint or soft-tissue problem</strong> that could be made worse by becoming more physically active?',
          'Answer no if you had a problem in the past but it does not limit your current ability to be physically active.', listit=True),
    yesno(7, 'h7_supervised', 'Has a doctor ever told you that you should only take part in <strong>medically supervised</strong> physical activity?'),
    '</div>',
    choice('conditions', 'Do you live with any of these conditions? Tick every one that applies.', CONDITIONS, multi=True, cols=1, none='None of these'),
    area('conditions_details', 'Your condition(s), medication and anything your doctor has told you to avoid', r=False, rows=3,
         ph='Leave blank if none apply.'),
    area('injuries', 'Current or past injuries, pain or movements that feel uncomfortable', r=False, rows=3,
         ph='e.g. Left knee pain on deep squats since 2023; lower back tightness after long drives.'),
    '<div class="q-flag q-full" data-flag-notice hidden role="status"><p class="q-flag__title">Before you begin training</p>'
    '<p>Because you answered yes or ticked a condition, please complete the free <strong>ePARmed-X+</strong> at '
    '<a href="https://eparmedx.com" target="_blank" rel="noopener">eparmedx.com</a>, or speak to your doctor or a qualified exercise professional. '
    'Still submit this questionnaire: Mansoor reviews every yes personally and will contact you if anything needs adjusting before your programme is sent.</p></div>',
]))

p3 = part(3, 'Training background', 'This decides which version of your programme you receive, so please be as accurate as you can.', ''.join([
    choice('training_status', 'Which best describes you right now?', [
        ('Never trained consistently', 'I have not followed a structured training routine before, or only for a few weeks.'),
        ('Returning after a break', 'I trained regularly before but I am not training at the moment.'),
        ('Currently training', 'I am training regularly now.')]),
    reveal('training_status=Returning after a break',
        select('returning_trained_for', 'How long did you train for, before you stopped?', TRAIN_LEN)
        + select('returning_break', 'How long ago did you stop?', ['Less than 3 months', '3 to 6 months', '6 to 12 months', '1 to 2 years', 'More than 2 years'])),
    reveal('training_status=Currently training',
        select('current_trained_for', 'How long have you been training consistently?', TRAIN_LEN)
        + select('current_days', 'How many days a week do you train now?', ['1', '2', '3', '4', '5', '6', '7'])),
    choice('training_types', 'What kinds of training have you done?', [
        'Free weights (barbells, dumbbells)', 'Gym machines and cables', 'Cardio machines', 'Running, cycling or swimming',
        'Group classes (e.g. HIIT, CrossFit, spin)', 'Bodyweight or calisthenics', 'Yoga or Pilates', 'Team or racket sports', 'None yet'],
        multi=True, cols=2, r=False, none='None yet'),
    '<fieldset class="q-field q-full q-matrix" data-label="Lift familiarity"><legend class="wybe-label">How familiar are you with these movements?'
    + req(True) + '</legend><p class="q-hint q-hint--top">Honesty here keeps you safe: your first weeks are set from it.</p>'
    '<div class="q-matrix__head" aria-hidden="true"><span></span><span>Never done it</span><span>Done it with guidance</span><span>Confident on my own</span></div>'
    + ''.join(
        f'<div class="q-matrix__row" role="radiogroup" aria-label="{lift}"><span class="q-matrix__lift">{lift}</span>'
        + ''.join(f'<label class="q-opt q-opt--cell"><input type="radio" name="lift_{key}" value="{v}"{" required" if i == 0 else ""}>'
                  f'<span class="q-opt__box" aria-hidden="true"></span><span class="q-opt__label q-matrix__mobile">{v}</span></label>'
                  for i, v in enumerate(['Never done it', 'Done it with guidance', 'Confident on my own']))
        + '</div>'
        for lift, key in [('Squat (back or front)', 'squat'), ('Deadlift', 'deadlift'), ('Bench or dumbbell press', 'press'),
                          ('Overhead press', 'overhead'), ('Cable and machine exercises', 'cables')])
    + '</fieldset>',
    choice('equipment', 'Where will you train?', [
        ('Full commercial gym', 'Barbells, dumbbells, cable machines and leg machines.'),
        ('Home gym', 'Barbell and rack, dumbbells, possibly a cable station.'),
        ('Limited equipment', 'Dumbbells, bands or a bench only.'),
        ('No equipment', 'Bodyweight only.')],
        hint='WYBE programmes are written for a full commercial gym. If you train elsewhere, say so here and Mansoor will advise.'),
    select('days_available', 'How many days a week can you realistically train?', ['3', '4', '5', '6', '7'],
           hint='The programmes are built on 6 training days plus 1 optional day.'),
    select('session_length', 'How long can each session be?', ['30 minutes', '45 minutes', '60 minutes', '75 minutes', '90 minutes or more']),
    select('training_time', 'When do you usually train?', ['Early morning', 'Late morning', 'Afternoon', 'Evening', 'Late night', 'It varies'], r=False),
    choice('cardio', 'Which cardio would you choose?', ['Running', 'Rowing', 'Cycling', 'Swimming'], multi=True, cols=4,
           hint='The programme lets you pick one each cardio day. Tick every one you can do.'),
]))

p4 = part(4, 'Your goals', '', ''.join([
    choice('goal_primary', 'What is your main goal?', [
        'Lose body fat', 'Build muscle', 'Get stronger', 'Improve fitness and stamina',
        'Improve general health', 'Train for a sport or event', 'Other'], cols=2),
    area('goal_detail', 'Describe your goal in your own words', ph='What would you like to be different in three, six or twelve months, and why does it matter to you now?', rows=3),
    text('target_weight', 'Target weight (kg), if you have one', r=False, typ='number', extra='min="35" max="250" step="0.1" inputmode="decimal"'),
    text('event_date', 'Event or deadline, if any', r=False, ph='e.g. Wedding, 12 March'),
    area('obstacles', 'What has stopped you reaching this goal before?', r=False, rows=2, ph='e.g. Long work hours, travel, lost motivation after a few weeks, injury.'),
    choice('readiness', 'How ready are you to commit to the programme?', [
        ('Ready now', 'I am ready to start this week and follow it consistently.'),
        ('Mostly ready', 'I want to start, but I expect some weeks to be difficult.'),
        ('Not sure yet', 'I am unsure I can keep it up at the moment.')]),
]))

DIETS = [
    ('Non-vegetarian', 'I eat meat, poultry, fish, seafood, eggs and dairy.'),
    ('Pescatarian', 'Fish, seafood, eggs and dairy. No meat or poultry.'),
    ('Eggetarian', 'Eggs and dairy. No meat, poultry, fish or seafood.'),
    ('Vegetarian', 'Dairy. No eggs, meat, poultry, fish or seafood.'),
    ('Vegan', 'No animal products at all, including dairy, eggs and honey.'),
    ('Other', 'Describe it in the box below.'),
]

p5 = part(5, 'Food history', 'There are no right or wrong answers. Describe how you actually eat on a typical day, not how you think you should.', ''.join([
    choice('diet_type', 'Which best describes how you eat?', DIETS, cols=2,
           hint='Your programme&rsquo;s food options are matched to this.'),
    area('diet_other', 'Anything to add about how you eat', r=False, rows=2, ph='e.g. Chicken and fish only, no red meat; vegetarian on Tuesdays.'),
    choice('food_rules', 'Religious, cultural or personal food rules', [
        'Halal only', 'No pork', 'No beef', 'Jain (no root vegetables, onion or garlic)',
        'Regular fasting (e.g. Ramadan or intermittent fasting)', 'None', 'Other'], multi=True, cols=2, none='None'),
    choice('allergies', 'Food allergies or intolerances', [
        'None', 'Milk or lactose', 'Gluten or wheat (including coeliac disease)', 'Peanuts', 'Tree nuts', 'Eggs',
        'Fish', 'Shellfish', 'Soy', 'Sesame', 'Other'], multi=True, cols=2, none='None'),
    area('allergy_details', 'Allergy details and how severe the reaction is', r=False, rows=2,
         ph='e.g. Peanut allergy, carries an EpiPen; mild bloating with milk.'),
    area('food_dislikes', 'Foods you dislike or will not eat', r=False, rows=2),
    select('meals_per_day', 'How many meals do you eat on a typical day?', ['1', '2', '3', '4', '5 or more']),
    select('snacks_per_day', 'How many snacks?', ['None', '1', '2', '3 or more']),
    '<div class="q-full q-sub"><p class="q-sub__title">A typical day of eating</p><p class="q-hint q-hint--top">Write what you usually eat and drink, with rough amounts and times. Write &ldquo;skip&rdquo; for a meal you usually miss.</p></div>',
    area('day_breakfast', 'Breakfast or first meal', ph='e.g. 8am: 2 eggs, 2 slices toast, black coffee', rows=2),
    area('day_lunch', 'Lunch', ph='e.g. 1pm: rice, chicken curry, salad, water', rows=2),
    area('day_dinner', 'Dinner', ph='e.g. 9pm: 2 chapatis, dal, vegetables', rows=2),
    area('day_snacks', 'Snacks and drinks between meals', r=False, ph='e.g. 4pm: tea with sugar, biscuits; fruit juice', rows=2),
    select('water', 'Water per day', ['Less than 1 litre', '1 to 2 litres', '2 to 3 litres', 'More than 3 litres']),
    select('caffeine', 'Coffee, tea or energy drinks per day', ['None', '1 to 2', '3 to 4', '5 or more']),
    select('sugary', 'Sweets, desserts or sugary drinks', ['Rarely', 'A few times a week', 'Once a day', 'Several times a day']),
    select('alcohol', 'Alcohol', ['None', 'Occasionally', '1 to 3 times a week', '4 or more times a week']),
    select('eating_out', 'Restaurant, takeaway or delivery meals per week', ['0 to 1', '2 to 4', '5 to 7', 'More than 7']),
    select('cooking', 'Who prepares most of your meals?', ['I cook for myself', 'Family member', 'A cook or home help', 'Mostly eat out or order in', 'Office or catering meals']),
    text('cuisines', 'Cuisines you enjoy most', r=False, ph='e.g. Indian, Arabic, Mediterranean, Filipino'),
    area('supplements', 'Supplements you currently take', r=False, rows=2, ph='e.g. Whey protein after training, vitamin D daily'),
    area('past_diets', 'Diets you have tried before, and how they went', r=False, rows=2, ph='e.g. Keto for 2 months, lost 6 kg then regained it'),
]))

p6 = part(6, 'Lifestyle and recovery', '', ''.join([
    select('activity', 'How active is your work or daily routine?', [
        'Mostly sitting (desk or driving)', 'Mixed sitting and walking', 'Mostly on my feet', 'Physically demanding work']),
    select('steps', 'Average daily steps, if you know them', ['Under 5,000', '5,000 to 8,000', '8,000 to 12,000', 'Over 12,000', 'I do not know'], r=False),
    select('sleep_hours', 'Hours of sleep on a typical night', ['Less than 5', '5 to 6', '6 to 7', '7 to 8', 'More than 8']),
    select('sleep_quality', 'How well do you sleep?', ['Well, I wake up rested', 'Fairly well', 'Poorly, I often wake up tired']),
    select('stress', 'Your stress level most weeks', ['Low', 'Moderate', 'High', 'Very high']),
    select('shift_work', 'Do you work shifts or nights?', ['No', 'Yes, rotating shifts', 'Yes, night shifts']),
    area('schedule', 'Anything about your schedule Mansoor should plan around', r=False, rows=2, ph='e.g. Travel two weeks a month, gym closed on Fridays, school runs at 7am.'),
    area('notes', 'Anything else you would like Mansoor to know', r=False, rows=3),
]))

p7 = part(7, 'Declaration and consent', '', ''.join([
    choice('declaration', 'Declaration', [(
        'I confirm my answers are true and complete',
        'I have answered honestly. I understand that physical activity carries an inherent risk of injury and that I take part voluntarily and at my own risk. '
        'Where I have answered yes or ticked a condition, I will complete the ePARmed-X+ or obtain medical clearance before I begin. I will tell WYBE if my health changes.')],
        multi=True, hint=''),
    choice('consent_health', 'Health information', [(
        'I consent to WYBE using my health, body and food information',
        'WYBE uses these answers only to screen you for exercise, choose and personalise your programme, and support you during it. They are sent by email '
        'through the form processor named in the Privacy Policy, are never sold or used for advertising, and are kept as set out in that policy. '
        'You can withdraw consent or ask for your data to be deleted at any time by emailing mansoor@wybe.fit.')],
        multi=True),
    choice('consent_terms', 'Terms', [(
        'I have read the Terms of Service',
        'Including that digital programmes are non-refundable once purchased.')],
        multi=True),
    '<p class="q-legal q-full">Read the <a href="/privacy-policy.html" target="_blank" rel="noopener">Privacy Policy</a> and '
    '<a href="/terms-of-service.html" target="_blank" rel="noopener">Terms of Service</a>. Your answers are saved on this device as you type, '
    'so you can come back to finish. They are cleared from this device when you submit.</p>',
]))

STYLE = '''
  <style>
    body { background-color: #1E1E1E; color: #FFFFFF; }
    .q-wrap { max-width: 860px; margin: 0 auto; padding: 0 24px; }
    .q-hero { padding: 160px 0 56px; }
    .q-hero h1 { font-family: 'Inter', sans-serif; font-weight: 900; font-size: clamp(40px, 6vw, 64px); line-height: 1.05; color: #fff; margin: 0 0 24px; }
    .q-hero__lead { font-family: 'Raleway', sans-serif; font-size: 18px; line-height: 1.5; color: rgba(255,255,255,.72); max-width: 620px; }
    .q-rule { width: 48px; height: 3px; background: #FF6600; margin: 0 0 24px; }
    .q-steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.1); margin-top: 40px; }
    .q-steps > div { background: #1E1E1E; padding: 20px; }
    .q-steps b { display: block; font-family: 'Inter', sans-serif; font-weight: 900; font-size: 13px; letter-spacing: .12em; text-transform: uppercase; color: #FF6600; margin-bottom: 8px; }
    .q-steps span { font-family: 'Raleway', sans-serif; font-size: 14px; line-height: 1.5; color: rgba(255,255,255,.72); }
    .q-progress { position: sticky; top: 0; z-index: 40; height: 3px; background: rgba(255,255,255,.08); }
    .q-progress span { display: block; height: 100%; width: 0; background: #FF6600; transition: width .3s ease; }
    .q-part { padding: 56px 0; border-top: 1px solid rgba(255,255,255,.12); }
    .q-kicker { font-family: 'Inter', sans-serif; font-weight: 600; font-size: 12px; letter-spacing: .2em; text-transform: uppercase; color: rgba(255,255,255,.55); margin: 0 0 12px; }
    .q-h2 { font-family: 'Inter', sans-serif; font-weight: 900; font-size: clamp(28px, 4vw, 40px); line-height: 1.1; color: #fff; margin: 0 0 20px; }
    .q-intro { font-family: 'Raleway', sans-serif; font-size: 16px; line-height: 1.55; color: rgba(255,255,255,.72); max-width: 680px; margin: 0 0 32px; }
    .q-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24px 20px; }
    .q-full, .q-reveal { grid-column: 1 / -1; }
    .q-field { margin: 0; padding: 0; border: 0; min-width: 0; }
    fieldset.q-field legend { padding: 0; }
    .q-optional { text-transform: none; letter-spacing: 0; font-weight: 400; color: rgba(255,255,255,.45); }
    .q-input { width: 100%; background: transparent; color: #fff; border: 1px solid rgba(255,255,255,.2); padding: 12px 16px; font-family: 'Raleway', sans-serif; font-size: 16px; line-height: 1.4; border-radius: 0; }
    .q-input::placeholder { color: rgba(255,255,255,.32); }
    .q-input:focus { outline: none; border-color: #FF6600; }
    textarea.q-input { resize: vertical; }
    .q-select { appearance: none; -webkit-appearance: none; cursor: pointer; padding-right: 40px;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1l5 5 5-5' stroke='%23FF6600' stroke-width='2' fill='none'/%3E%3C/svg%3E");
      background-repeat: no-repeat; background-position: right 16px center; }
    .q-select option { background: #1E1E1E; color: #fff; }
    .q-hint { font-family: 'Raleway', sans-serif; font-size: 13px; line-height: 1.5; color: rgba(255,255,255,.55); margin: 8px 0 0; }
    .q-hint--top { margin: 0 0 12px; }
    .q-opts { display: grid; gap: 10px; }
    .q-opts--2 { grid-template-columns: 1fr 1fr; }
    .q-opts--4 { grid-template-columns: repeat(4, 1fr); }
    .q-opt { position: relative; display: flex; gap: 12px; align-items: flex-start; border: 1px solid rgba(255,255,255,.16); padding: 14px 16px; cursor: pointer; transition: border-color .2s, background-color .2s; }
    .q-opt:hover { border-color: rgba(255,255,255,.4); }
    .q-opt input { position: absolute; opacity: 0; width: 1px; height: 1px; }
    .q-opt__box { flex: 0 0 18px; width: 18px; height: 18px; margin-top: 2px; border: 1.5px solid rgba(255,255,255,.5); }
    .q-opt input[type=radio] + .q-opt__box { border-radius: 50%; }
    .q-opt:has(input:checked) { border-color: #FF6600; background: rgba(255,102,0,.08); }
    .q-opt input:checked + .q-opt__box { border-color: #FF6600; background: #FF6600; box-shadow: inset 0 0 0 3px #1E1E1E; }
    .q-opt:has(input:focus-visible) { outline: 2px solid #FF6600; outline-offset: 2px; }
    .q-opt__text { display: flex; flex-direction: column; gap: 4px; }
    .q-opt__label { font-family: 'Raleway', sans-serif; font-weight: 600; font-size: 15px; line-height: 1.4; color: #fff; }
    .q-opt__desc { font-family: 'Raleway', sans-serif; font-size: 13px; line-height: 1.5; color: rgba(255,255,255,.6); }
    .q-yn-wrap { border-top: 1px solid rgba(255,255,255,.12); }
    .q-yn-head { display: grid; grid-template-columns: 1fr 72px 72px; gap: 8px; padding: 10px 0; font-family: 'Inter', sans-serif; font-weight: 600; font-size: 11px; letter-spacing: .16em; text-transform: uppercase; color: rgba(255,255,255,.55); text-align: center; }
    .q-yn { display: grid; grid-template-columns: 1fr 152px; gap: 8px 16px; align-items: start; border: 0; border-bottom: 1px solid rgba(255,255,255,.12); margin: 0; padding: 16px 0; }
    .q-yn__q { display: flex; gap: 16px; font-family: 'Raleway', sans-serif; font-size: 15px; line-height: 1.5; color: rgba(255,255,255,.88); padding: 0; float: left; width: 100%; }
    .q-yn__q strong { color: #fff; font-weight: 600; }
    .q-yn__n { font-family: 'Inter', sans-serif; font-weight: 900; color: #FF6600; min-width: 16px; }
    .q-yn__note { display: block; font-size: 13px; color: rgba(255,255,255,.5); margin-top: 4px; }
    .q-yn__a { display: grid; grid-template-columns: 72px 72px; gap: 8px; }
    .q-opt--pill { justify-content: center; padding: 10px 0; }
    .q-yn__list { grid-column: 1 / -1; padding-left: 32px; }
    .q-matrix__head, .q-matrix__row { display: grid; grid-template-columns: 1.4fr repeat(3, 1fr); gap: 8px; align-items: center; }
    .q-matrix__head { font-family: 'Inter', sans-serif; font-weight: 600; font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: rgba(255,255,255,.55); text-align: center; padding-bottom: 8px; }
    .q-matrix__row { padding: 8px 0; border-top: 1px solid rgba(255,255,255,.1); }
    .q-matrix__lift { font-family: 'Raleway', sans-serif; font-weight: 600; font-size: 15px; color: #fff; }
    .q-opt--cell { justify-content: center; padding: 12px 0; }
    .q-matrix__mobile { display: none; }
    .q-sub { margin-top: 8px; }
    .q-sub__title { font-family: 'Raleway', sans-serif; font-weight: 600; font-size: 20px; color: #fff; margin: 0 0 6px; }
    .q-reveal[hidden], [data-show-if][hidden] { display: none !important; }
    .q-flag { border-left: 3px solid #FF6600; background: rgba(255,102,0,.08); padding: 16px 20px; font-family: 'Raleway', sans-serif; font-size: 14px; line-height: 1.55; color: rgba(255,255,255,.85); }
    .q-flag p { margin: 0; }
    .q-flag__title { font-family: 'Inter', sans-serif; font-weight: 900; font-size: 13px; letter-spacing: .12em; text-transform: uppercase; color: #FF6600; margin-bottom: 6px !important; }
    .q-flag a, .q-legal a { color: #FF6600; text-decoration: underline; }
    .q-legal { font-family: 'Raleway', sans-serif; font-size: 13px; line-height: 1.55; color: rgba(255,255,255,.6); margin: 0; }
    .q-submit { padding: 8px 0 120px; }
    .q-btn { display: block; width: 100%; background: #FF6600; color: #1E1E1E; border: 0; font-family: 'Inter', sans-serif; font-weight: 600; font-size: 14px; letter-spacing: .16em; text-transform: uppercase; padding: 20px; cursor: pointer; transition: filter .2s; }
    .q-btn:hover { filter: brightness(1.08); }
    .q-btn:disabled { opacity: .6; cursor: wait; }
    .q-error { display: none; margin-top: 16px; border-left: 3px solid #FF6600; padding: 12px 16px; font-family: 'Raleway', sans-serif; font-size: 14px; line-height: 1.5; color: #fff; background: rgba(255,102,0,.1); }
    .q-error.is-on { display: block; }
    .q-error a { color: #FF6600; text-decoration: underline; }
    .q-field.is-invalid .q-input, fieldset.is-invalid .q-opt, .q-yn.is-invalid .q-opt { border-color: #FF6600; }
    .q-done { padding: 180px 0 160px; }
    .q-done h1 { font-family: 'Inter', sans-serif; font-weight: 900; font-size: clamp(36px, 5vw, 56px); line-height: 1.1; margin: 0 0 24px; }
    .q-done p { font-family: 'Raleway', sans-serif; font-size: 17px; line-height: 1.55; color: rgba(255,255,255,.75); max-width: 600px; margin: 0 0 16px; }
    .q-hp { position: absolute; left: -9999px; width: 1px; height: 1px; overflow: hidden; }
    @media (max-width: 720px) {
      .q-hero { padding: 128px 0 40px; }
      .q-grid, .q-opts--2 { grid-template-columns: 1fr; }
      .q-opts--4 { grid-template-columns: 1fr 1fr; }
      .q-steps { grid-template-columns: 1fr; }
      .q-yn { grid-template-columns: 1fr; }
      .q-yn-head { display: none; }
      .q-yn__a { padding-left: 32px; grid-template-columns: 1fr 1fr; }
      .q-yn__list { padding-left: 32px; }
      .q-matrix__head { display: none; }
      .q-matrix__row { grid-template-columns: 1fr; }
      .q-opt--cell { justify-content: flex-start; padding: 10px 14px; }
      .q-matrix__mobile { display: inline; font-weight: 400; font-size: 14px; }
    }
  </style>
'''

SCRIPT = open(SITE + '/../questionnaire-src/questionnaire.js', encoding='utf-8').read() if False else None

page = (head_top
    + '  <title>Programme Questionnaire | WYBE</title>\n'
    + '  <meta name="description" content="The WYBE programme questionnaire: health screening, training background and food history, completed after purchase so your programme fits you.">\n'
    + '  <meta name="robots" content="noindex, nofollow">\n'
    + '  <link rel="canonical" href="https://wybe.fit/questionnaire.html">\n'
    + css_links + STYLE
    + '</head>\n<body class="text-cream">\n\n' + header
    + '''
  <main id="main" tabindex="-1">
    <div class="q-progress" aria-hidden="true"><span data-progress></span></div>
    <div class="q-wrap" data-q-page>
      <div class="q-hero">
        <p class="q-kicker">Step two &middot; After your purchase</p>
        <h1>Programme<br>Questionnaire</h1>
        <div class="q-rule"></div>
        <p class="q-hero__lead">Your answers tell Mansoor which version of your programme fits you, and what to plan around. It takes about fifteen minutes. Answer as fully and honestly as you can.</p>
        <div class="q-steps">
          <div><b>01 &middot; You answer</b><span>Seven short parts: you, your health, your training, your goals, your food and your routine.</span></div>
          <div><b>02 &middot; Mansoor reviews</b><span>Every questionnaire is read personally, including every health answer.</span></div>
          <div><b>03 &middot; You receive it</b><span>Your personalised programme is emailed within 48 to 72 hours.</span></div>
        </div>
      </div>

      <form id="wybe-questionnaire" novalidate>
        <label class="q-hp" aria-hidden="true">Leave this empty <input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off"></label>
'''
    + '\n'.join('        ' + p for p in [p1, p2, p3, p4, p5, p6, p7])
    + '''
        <div class="q-submit">
          <button type="submit" class="q-btn">Submit questionnaire</button>
          <div class="q-error" role="alert" data-error></div>
        </div>
      </form>
    </div>

    <div class="q-wrap q-done" data-q-done hidden>
      <p class="q-kicker">Questionnaire received</p>
      <h1>Thank you, <span data-first-name></span>.</h1>
      <div class="q-rule"></div>
      <p>Mansoor will review your answers personally and email your programme to <strong data-done-email></strong> within 48 to 72 hours.</p>
      <p data-done-flag hidden>Because you answered yes to a health question, Mansoor may contact you first. Until then, please complete the free <a href="https://eparmedx.com" target="_blank" rel="noopener" style="color:#FF6600;text-decoration:underline">ePARmed-X+</a> or speak to your doctor before starting.</p>
      <p>Questions in the meantime? <a href="https://wa.me/971527530530" target="_blank" rel="noopener" style="color:#FF6600;text-decoration:underline">Message Mansoor on WhatsApp</a>.</p>
    </div>
  </main>

''' + footer
    + ''.join(scripts)
    + '  <script src="/js/questionnaire.js" defer></script>\n'
    + '</body>\n</html>\n')

open(SITE + '/questionnaire.html', 'w', encoding='utf-8').write(page)
print('written', len(page))
