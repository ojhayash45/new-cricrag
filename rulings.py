import re

def ruling(question, rows, formats):
    """Return a decision only for facts covered by a specific clause."""
    q = re.sub(r'[-\u2010-\u2015]', ' ', question.lower())
    def has(pattern):
        return bool(re.search(r'\b(?:'+pattern+r')\b', q))

    def cite(numbers, headline, reason, evidence):
        selected = []
        for fmt in sorted(formats):
            matches = []
            for number, phrase in zip(numbers,evidence):
                hit = next((r for r in rows if r['format']==fmt and r['law']==number.split('.')[0]
                            and r['section']==number and phrase in r['text'].lower()),None)
                if not hit:
                    break
                matches.append(hit)
            if len(matches)==len(numbers):
                selected.extend(matches)
        if not selected:
            return None
        sources=[{k:r[k] for k in ('format','law','section','page','end')} for r in selected]
        return [dict(headline=headline,reason=reason,sources=sources,
                     text='\n\n'.join(dict.fromkeys(r['text'] for r in selected)))]

    if has('who won|who was|who is|scorecard|yesterday|world cup|which player|last match'):
        return None
    if has('pitch') and has('long|length|width|wide|dimensions|yards|metres|meters|size') and not has('ball|delivery|boundary'):
        return cite(['6.1'],'22 yards (20.12 m) long, 10 ft (3.05 m) wide.','',['22 yards/20.12 m'])
    if has('balls|deliveries') and has('over') and has('how many|number') and not has('no ball|wide|illegal|dead'):
        return cite(['17.1'],'6 valid balls per over.','',['6 valid balls'])

    noball=has(r'no\s*ball')
    free=has(r'free\s*hit')
    wide=has('wide')
    caught=has('caught|catch|catches|caught out')
    bowled=has('clean bowled|out bowled|is bowled|gets bowled|was bowled|bowled out|bowled on|bowled off')
    stumped=has('stumped|stumping')
    runout=has(r'run\s*out')
    lbw=has('lbw|leg before wicket')
    hit=has('hit wicket')
    decision=has('out|dismissed|dismissal') or any([caught,bowled,stumped,lbw,hit,runout])
    if re.fullmatch(r'(?:is (?:he|she|it|the batter) )?out(?: or not(?: out)?)?[?.! ]*',q):
        return [dict(headline='More details needed',reason='How was the wicket broken or the ball caught? Was it a legal delivery?',sources=[],text='')]
    if not decision:
        return None
    if has('not a no ball|not a wide|not a free hit|no free hit|overturned|revoked|not called|wasn.t a no ball'):
        return None
    if lbw and not (free or noball or wide):
        if has(r'(?:pitches|pitched|pitching) outside (?:the )?leg(?: stump)?'):
            return cite(['36.1.2'],'NOT OUT','A ball pitching outside leg stump cannot result in LBW.',['on the off side'])
        if has('bat first|inside edge|bat before|hit the bat first'):
            return cite(['36.1.3'],'NOT OUT for LBW','The ball touched the bat before hitting the batter.',['previously touched'])
        return cite(['36.1'],'OUT only if all five LBW conditions apply','Check the delivery, pitching, bat contact, impact and whether the ball would have hit the wicket.',['36.1.5'])
    if runout and not (free or wide or stumped):
        return cite(['38.1'],'OUT if the run-out conditions apply','A fielder must fairly break the wicket while the ball is live and the batter is out of their ground. Clause 38.2 lists exceptions.',['38.2'])
    if stumped and not (free or noball):
        return cite(['39.1.1'],'OUT if the stumping conditions apply','Except under 39.3, the keeper alone must fairly break the wicket with the striker out of ground, no run attempted and no no-ball.',['39.3'])
    if free or noball or wide:
        if free and formats=={'Test'}:
            return []
        if free or noball:
            numbers=['21.18']
            evidence=['clause 38 (run out)']
            if free:
                numbers.insert(0,'21.19.2')
                evidence.insert(0,'apply for a no ball')
            allowed='Only run out, obstructing the field or hitting the ball twice can dismiss a batter.'
            blocked=caught or bowled or lbw or hit or stumped
        else:
            numbers=['22.9']
            evidence=['clause 39 (stumped)']
            allowed='A wide allows only stumping, run out, hit wicket or obstructing the field.'
            blocked=caught or bowled or lbw
        if blocked and not (runout or has('obstructing|twice|attempting a run')):
            return cite(numbers,'NOT OUT',allowed,evidence)
        return cite(numbers,'Dismissal is possible',allowed,evidence)
    if caught:
        if has('one bounce catch|caught after one bounce|caught on one bounce') or (has('bounced|touches the ground|touched the ground|hit the ground') and has('before the catch|before being caught|before it was caught|before the fielder') and not has('before the bat|before hitting the bat')):
            return cite(['33.1'],'NOT OUT by catch','The ball must be caught before it touches the ground.',['before it touches the ground'])
        return cite(['33.1'],'OUT if the catch is fair','A legal delivery must touch the bat before any fielder touches it. The fielder must complete a fair catch before the ball hits the ground.',['fair catch'])
    if bowled:
        if has('off the umpire|deflected off an umpire|hit the umpire first'):
            return cite(['32.1.2'],'NOT OUT bowled','The ball touched an umpire before striking the wicket.',['an umpire'])
        return cite(['32.1.1','32.1.2'],'OUT if bowled legally','The delivery must break the wicket without first touching another player or umpire. Contact with the striker’s bat or body is allowed.',['out bowled','any other player'])
    return None

def compact(text,sources,question):
    section=sources[0]['section']
    if section=='13.9.1' and re.search(r'No bowler shall bowl more than \d+ overs',text):
        headline=re.search(r'\d+ overs',text)[0]+' per bowler in a full innings.'
    elif len(text)<=175:
        headline=text
    else:
        headline='See clause '+section+' for the full conditions.'
    reason=''
    if headline.startswith('See clause'):
        sentences=re.split(r'(?<=[.!?])\s+(?=[A-Z])',text)
        excerpt=sentences[0]
        reason=excerpt if len(excerpt)<=185 else excerpt[:180].rsplit(' ',1)[0]+'…'
    if re.search(r'\b(out|dismissed|lbw|stumped|run out)\b',question,re.I) and not headline.startswith('See clause'):
        reason=headline
        headline='Check the dismissal conditions'
    return dict(headline=headline,reason=reason,text=text,sources=sources)
