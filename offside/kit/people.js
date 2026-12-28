// The 240 townspeople put together from the building blocks. Parts: see person.js.
const rnd = s => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
const HS = ['short', 'spiky', 'puff', 'tail', 'bob', 'buns', 'part', 'long', 'messy', 'locks', 'plaits', 'bowl', 'crest', 'slick', 'perm'], HC = ['n', 'N', 'k', 'o', 'Y', 'T', 'R'], MO = ['smile', 'joy', 'calm', 'focus', 'sparkle', 'doubt', 'hold'];
// n people who differ in hair and face; o: b body, t clothes, per people in a row, m moods, p stances, hats
const gang = (n, t, { b = 'norm', per = 7, seed = 7, m = MO, p = ['stand', 'hips', 'wave', 'back'], ex = [''], z = 1, gap = 52, hs = HS, hc = HC, num = 0, up = 34 } = {}) => {
  const r = rnd(seed), T = [].concat(t), B = [].concat(b), out = [], rows = Math.ceil(n / per); let k = 0;
  for (let j = rows - 1; j >= 0; j--) { const c = j === rows - 1 ? n - per * (rows - 1) : per; for (let i = 0; i < c; i++, k++) out.push(`b:${B[k % B.length]} hr:${hs[(k * 4 + (seed % 7)) % hs.length]},${hc[(k * 3 + (seed % 5)) % hc.length]} ${T[k % T.length]} m:${m[(k * 2 + 1) % m.length]} p:${p[Math.floor(r() * p.length)]} ${ex[k % ex.length]} ${num ? `n:${num + k}` : ''} z:${z} x:${((i - (c - 1) / 2) * gap + (j % 2 ? gap * .25 : 0)).toFixed(0)} y:${j * up}`); } return out.join(' & ');
};
const plain = ['top:shirt,r bot:trousers,B', 'top:long,g,w,hoops bot:trousers,N', 'top:dress,p,w,dots bot:none', 'top:suit,S,r bot:trousers,S', 'top:hoodie,o,w bot:trousers,k', 'top:shirt,w,b,stripes bot:skirt,b', 'top:long,y bot:trousers,G', 'top:coat,n,w bot:trousers,K', 'top:dress,c,y,flowers,r bot:none', 'top:long,m,w,zig bot:trousers,P'];
const school = ['top:suit,B,r bot:shorts,S so:w', 'top:suit,B,r bot:skirt,S so:w'], blue = 'top:shirt,b,w,line bot:shorts,w so:b', red = 'top:shirt,r,w,band bot:shorts,w so:r', white = 'top:shirt,w,Y,sash bot:shorts,w so:Y', green = 'top:shirt,g,l,half bot:shorts,G so:l', lemon = 'top:shirt,y,g,line bot:shorts,g so:y';
export default `
001|b:tall hr:bun,N top:long,m,w,dots bot:skirt,N on:specs in:R,186,1.4,0,20 p:show m:smile sh:N
002|b:kid hr:messy,o top:long,s,b,hoops bot:trousers,b in:R,3,.7,0,40 p:hold m:sad on:freckles
003|${gang(19, school, { b: 'kid', per: 10, gap: 40, p: ['stand', 'back', 'wave', 'cheer'], seed: 21, up: 30 })}
004|b:norm hr:bob,k hat:nurse top:dress,w,c bot:none on:stetho sh:w in:R,2,1,0,30 p:hold m:smile
005|b:baby hr:one,n top:shirt,c bot:shorts,w m:cry sh:none p:cheer |t L 5 14 14 26 N 1
006|b:tall hr:short,n top:shirt,l,k,line bot:shorts,k so:k in:R,8,1,0,20 p:up m:focus
007|b:belly hr:short,N bd:stub top:long,w,r,band bot:trousers,B hat:cap,r,w on:badge,r in:R,10,.8,0,70 p:show m:shout
008|b:norm hr:part,k top:suit,K,b bot:trousers,K in:R,96,1,0,40 p:walk m:sleepy & b:tall hr:tail,n top:coat,T,w bot:trousers,k in:R,222,1.4,0,30 p:hold m:sleepy & b:round hr:perm,o top:dress,g,w,dots bot:none on:bag,r p:walk m:blank & b:teen hr:messy,N top:hoodie,b,w bot:trousers,S hat:phones,r p:walk m:sleepy
010|b:wide hr:slick,k bd:stub ${blue} n:4 on:ribbon,y,CAPTAIN p:point m:shout
011|b:round hr:wisp,s bd:tash,s top:vest,n,w bot:trousers,N on:tie,r on:specs in:R,20,1.4,0,20 p:show m:sparkle
015|b:tall hr:slick,N bd:goat,N top:suit,P,y bot:trousers,P on:monocle on:bowtie,y in:R,35,1,0,30 p:bow m:calm
016|b:tall hr:part,s top:suit,k,w bot:trousers,k on:bowtie,k p:hold in:R,30,1,0,20 m:blank |t R 14 33 14 9 w 1
017|b:hunch hr:wisp,S top:long,L,G,tart bot:trousers,n in:L,11,1,0,90 p:point m:angry on:wrinkles
018|b:belly hr:bald,S bd:tash,S top:long,B bot:trousers,B hat:police,B on:badge,y in:R,38,1.4,90,20 p:show m:doubt
019|b:wide hr:crest,r top:vest,r,y,band bot:shorts,k on:whistle,s on:hband,y p:hips m:shout
020|${gang(5, ['top:long,c bot:trousers,S', 'top:hoodie,p,w bot:trousers,B', 'top:shirt,y bot:shorts,n'], { p: ['scared', 'shy', 'scared', 'hands'], m: ['fear', 'quiver', 'fear', 'cry'], b: ['norm', 'tall', 'round', 'teen', 'kid'], seed: 5, gap: 60 })}
021|b:hunch hat:wig top:gown,r bot:none on:collar,w on:square in:R,50,1.2,0,30 p:up m:grit
026|b:belly hr:short,s bd:tash,s top:long,b,y,line bot:trousers,k hat:cap,b,k on:badge,y in:R,194,1.4,0,20 p:show m:smile
027|b:norm hr:short,k top:vest,o,y,band sl:w bot:trousers,B hat:hard,y in:R,13,1.4,0,50 p:show m:focus & b:tall hr:tail,n top:vest,o,y,band bot:trousers,B hat:hard,w in:R,71,1,0,60 p:hold m:count & b:round hr:short,o bd:full,O top:vest,o,y,band bot:trousers,B hat:hard,y p:point m:shout
028|b:norm hr:part,N top:suit,b,y bot:trousers,k hat:headset p:hold m:shout
029|b:round hr:perm,O top:suit,m,o bot:trousers,k hat:headset in:R,335,1,0,40 p:hands m:jaw
031|b:norm hr:locks,n top:long,r,w,dots bot:trousers,B on:apron,y,w p:hips m:smile sh:r
032|b:belly hr:part,n bd:stub top:long,b,c,tart bot:trousers,N in:R,266,1.2,0,40 p:show m:smile
033|b:kid z:.85 hr:one,n top:shirt,y,b,band bot:shorts,b in:R,46,1,0,60 p:cheer m:joy
034|b:teen hr:bowl,N top:long,k,l,line bot:trousers,k hat:headset on:specs p:both m:sleepy in:R,73,1.4,0,30
035|b:kid hr:plaits,o top:dress,i,w,hearts bot:none in:R,76,1.6,0,20 p:cheer m:joy on:freckles sh:r
036|b:tall on:thief top:long,w,k,hoops bot:trousers,k hat:beanie,k,K in:R,79,.8,0,90 p:hold m:smug & b:round on:thief top:long,w,k,hoops bot:trousers,k hat:beanie,k,K p:hands m:fear & b:tiny on:thief top:long,w,k,hoops bot:trousers,k hat:beanie,k,K p:run m:joy & b:wide on:thief top:long,w,k,hoops bot:trousers,k hat:beanie,k,K p:fold m:angry & b:shortleg on:thief top:long,w,k,hoops bot:trousers,k hat:beanie,k,K p:shrug m:doubt
037|b:belly z:1.1 hr:slick,k bd:tash,k top:suit,k,r,pin bot:trousers,k hat:bowler,k,r on:chain,y in:R,60,1.2,0,40 p:show m:smug
038|b:wide z:1.08 hr:short,s bd:full,s top:long,B bot:trousers,B hat:police,B on:badge,y on:medal,r in:R,147,1.2,-40,20 p:hold m:angry
039|${gang(5, 'top:long,B bot:trousers,B hat:police,B on:badge,y', { p: ['salute', 'hips', 'salute', 'point'], m: ['focus', 'doubt', 'grit', 'focus'], b: ['norm', 'tall', 'round', 'teen', 'wide'], gap: 64, seed: 9 })}
040|b:norm hr:messy,S bd:stub top:long,o,k,line bot:trousers,k on:whistle,s in:R,464,.9,90,50 p:think m:dizzy
041|b:round hr:short,T bd:tash,T top:shirt,w,r,pin bot:trousers,S on:apron,w,r hat:chef in:R,93,1.6,20,20 p:show m:joy
042|b:norm hr:bob,R top:suit,G,y bot:skirt,G on:specs in:R,96,1.2,0,20 p:hold m:smile sh:k
043|b:hunch hr:slick,k top:suit,P,l bot:trousers,k on:monocle in:L,271,1,0,60 p:point m:grit
044|b:hunch hr:wisp,W bd:long,W top:long,l,k,band bot:trousers,k gl:n,1.3 p:keep m:grit on:wrinkles
045|b:norm hat:towel,w top:robe,c,w bot:none gl:g,1.4 sh:none p:keep m:blush
046|b:norm hr:short,N bd:tash,N top:long,r,y,line bot:trousers,B hat:cap,r,k on:bag,n in:R,188,1.8,0,30 p:show m:smile
047|b:norm hr:bun,n top:gown,w,W,flowers,W bot:none hat:flower,i,w in:R,104,1,0,20 p:hold m:love |b Q -26 118 -60 40 -70 4 70 4 60 40 26 118 #ffffffaa
048|b:norm hr:slick,k top:suit,k,w bot:trousers,k on:bowtie,w in:R,144,1,0,20 p:hold m:blush
049|b:tall hr:part,S top:coat,w,c bot:trousers,c on:stetho on:specs hat:light,k in:R,465,1.4,0,30 p:show m:focus
050|b:belly hr:bald,n bd:goat,n top:suit,n,y bot:trousers,N on:specs in:R,186,2,0,20 p:point m:count
051|${gang(6, ['top:suit,k,r bot:trousers,k', 'top:dress,r,y,stars bot:none', 'top:suit,p,y bot:trousers,p', 'top:dress,m,w,dots bot:none', 'top:long,y,r,hoops bot:trousers,k', 'top:dress,B,c,stars bot:none'], { p: ['cheer', 'wave', 'hips', 'cheer'], m: ['joy', 'smile', 'joy', 'hold'], ex: ['hat:party,y,r', 'hat:party,c,w', 'hat:party,i,y'], gap: 60, seed: 11 })}
052|b:norm hr:short,k top:tunic,c,w bot:trousers,w on:mask,c hat:light,k in:R,118,1.3,0,20 p:show m:sparkle
053|b:norm hr:short,n top:long,B bot:trousers,B hat:police,B on:badge,y in:R,121,1.4,0,30 p:show m:focus
054|b:tall hr:bun,S top:long,P,w,pin bot:skirt,k on:specs on:chain,s in:R,136,1.2,0,30 p:hold m:angry
055|b:round hr:puff,N top:vest,T,N,pin sl:w bot:trousers,K hat:beret,r in:R,125,1.4,0,50 p:hold m:sparkle on:strap,k
056|b:tall hr:quiff,Y top:suit,w,Y bot:skirt,Y on:rings,y on:chain,y in:R,133,1.4,0,30 p:hold m:smug on:lips,r
057|b:belly hr:short,k top:shirt,b,w,line bot:trousers,K on:scarf,b,w sk:#b493e6 p:cheer m:shout on:steam
058|b:wide hr:locks,N ${green} n:5 in:R,144,1,0,20 p:show m:love
059|b:norm hr:part,Y ${red} n:9 p:scared m:cry on:tears
060|b:tall hr:long,k top:long,k,w bot:trousers,k hat:beret,P on:scarf,p,w in:R,257,1,0,40 p:show m:sad
061|${gang(81, [blue, red, lemon, green, white, 'top:shirt,p,y,zig bot:shorts,P so:y'], { per: 21, gap: 26, seed: 81, up: 34, p: ['stand', 'run', 'cheer', 'run2'], b: ['norm', 'teen', 'tall', 'round'] })}
062|b:round hr:perm,s top:long,r,w,line bot:trousers,k hat:visor,r,k in:R,88,2,0,30 p:show m:smile
064|b:belly hr:wisp,n top:long,Y,N,tart bot:trousers,N on:pencil in:R,92,.9,0,20 p:show m:joy
065|b:wide hr:crest,k bd:stub top:vest,s,w bot:trousers,b sl:w in:R,44,.9,0,20 p:show m:grit belt:N
066|b:teen hr:tail,k top:coat,o,w bot:trousers,k in:R,28,1.6,0,20 in:L,67,1.4,0,20 p:hold m:sparkle
067|b:tall hr:slick,k top:suit,B,r bot:trousers,B on:square p:point m:smug |t R -34 26 22 16 N 2
068|b:belly hr:short,o bd:full,O top:vest,o,y,band sl:b bot:trousers,b hat:hard,y,w p:drive m:focus |b R -30 0 50 44 n 3
069|b:norm hr:part,n top:shirt,w,s,pin bot:trousers,K hat:hard,w on:tie,b on:pens in:R,82,1.2,0,40 p:hold m:count
070|b:norm hr:short,k top:long,B,w bot:trousers,k p:point m:sparkle & b:norm hr:long,n top:dress,i,w,stars bot:none p:shy m:love
072|b:tall hr:messy,W bd:goat,W top:coat,P,w bot:trousers,k hat:wizard,B on:specs in:R,170,.6,0,40 p:show m:sparkle
075|b:norm hr:bob,k top:shirt,w,s,pin bot:trousers,N hat:bowler,n,N on:tie,g in:R,266,1.2,0,40 p:hold m:doubt
077|b:wide top:armour,s bot:trousers,S hat:knight,r in:L,184,.8,0,50 in:R,292,1,0,10 sh:S p:show m:focus on:cape,r
078|b:wide hr:messy,k bd:full,k top:vest,T,n,dots bot:skirt,T in:R,185,1.6,0,10 sh:none p:show m:blank
079|b:kid hr:plaits,O top:dress,y,w,dots bot:none so:w in:R,412,1.4,0,50 p:cheer m:joy on:freckles
080|b:norm hr:bowl,n top:long,s,b,hoops bot:trousers,B on:scarf,b,w p:shrug m:blank
081|b:kid hr:short,n top:long,l,k bot:shorts,k so:l n:B in:L,246,.6,0,50 p:run m:joy
082|b:hunch hr:slick,s top:coat,k,w,shut bot:trousers,k on:shades hat:bowler,k,S in:R,59,1.4,0,40 p:hold m:smug
083|b:norm top:long,G,g,leaves bot:trousers,G hat:bush sl:g on:shades in:R,59,1.4,0,40 p:hold m:glance |t Q -30 -4 -36 16 -24 26 -10 18 4 28 18 18 32 24 36 4 30 -8 g; Q -20 6 -16 14 -10 8 G_; Q 8 6 14 14 18 8 G_
084|b:tall hr:slick,k bd:goat,k top:suit,R,k bot:trousers,k in:R,464,.9,0,50 p:fold m:smug
085|b:teen on:thief top:long,w,k,hoops bot:trousers,k hat:beanie,k,K sh:k in:R,79,.8,20,90 p:walk m:glance
086|b:round hr:wisp,N top:vest,Y,n,tart sl:w bot:trousers,n on:monocle hat:visor,G p:both m:doubt |t C 0 34 8 y; T 0 34 9 N $
087|b:wide hr:short,k ${red} p:carry m:grit & b:wide hr:messy,o ${red} p:carry m:pain |b L -80 86 80 86 w 6; L -80 86 -80 40 w 6; L 80 86 80 40 w 6; J -78 44 156 40 14 4 w 1
088|b:norm hr:messy,n ${red} n:8 p:bow m:dizzy on:sweat on:hband,w
089|b:teen hr:short,k top:long,k,y,line bot:trousers,k in:R,148,.8,0,10 p:up m:focus
090|b:belly hr:bald,k bd:full,k top:shirt,c bot:trousers,N on:apron,n,N in:R,330,2,0,30 p:show m:smile |t B -30 30 11
092|b:kid z:.9 hr:one,n top:suit,B,r bot:shorts,S so:w on:pack,y p:wave m:quiver
093|b:round hr:messy,n top:long,i,w,hearts bot:trousers,i hat:night,i sh:none in:R,180,1,40,40 p:show m:sleepy & b:tall hr:long,k top:gown,c,w,stars bot:none sh:none in:R,46,1,0,30 p:hold m:sleepy
094|b:teen hr:puff,k top:hoodie,p,l bot:trousers,k hat:phones,l in:R,224,1.6,0,50 p:both m:grit
095|b:kid hr:messy,Y top:shirt,k,l,zig bot:shorts,S in:R,224,1.5,0,50 p:both m:sparkle hat:headset
096|b:tall hr:long,N bd:stub top:shirt,k,w,band bot:trousers,B hat:phones,S in:R,28,1.6,60,20 p:up m:focus
097|b:round hr:perm,s top:dress,g,w,flowers,y bot:none hat:hairnet,i in:R,306,.8,0,60 p:show m:angry & b:tall hr:wisp,n top:vest,w bot:trousers,k p:fold m:doubt & b:kid hr:buns,k top:shirt,o bot:skirt,p p:wave m:joy & b:belly hr:bald,k top:long,r bot:trousers,S p:hips m:smile
098|b:baby hr:none top:shirt,y,k bot:shorts,k gl:g,1.1 p:keep m:grit sh:none
099|b:hunch hr:wisp,W bd:tash,W ${blue} n:99 in:L,11,1,0,90 p:kick m:grit on:wrinkles
100|b:kid hr:plaits,O top:shirt,g,w,band bot:shorts,w so:g n:7 p:kick m:joy on:freckles
101|b:round hr:short,k top:long,o,k bot:shorts,k gl:w,1.3 n:12 p:both m:fear & b:tall hr:spiky,Y top:long,i,k bot:shorts,k gl:c,1.3 n:13 p:keep m:dizzy & b:tiny hr:bowl,n top:long,l,k bot:shorts,k gl:r,1.4 n:14 p:cheer m:joy
102|${gang(4, 'top:long,l,k bot:shorts,k so:l', { b: 'kid', p: ['run', 'cheer', 'hold', 'wave'], gap: 56, seed: 12 })}
103|b:wide hr:short,n bd:full,n top:long,l,k,line bot:trousers,k in:L,246,.7,0,50 p:wave m:smile
104|b:norm hr:crest,y ${red} n:10 p:hips m:focus so:r
107|${gang(5, ['top:shirt,b,w,line bot:trousers,k', 'top:hoodie,b,w bot:skirt,w', 'top:long,b,w,hoops bot:trousers,S'], { b: 'kid', p: ['cheer', 'wave', 'cheer'], m: ['joy', 'sparkle', 'love'], ex: ['on:scarf,b,w', 'on:paint,b,w', 'hat:beanie,b,w'], gap: 50, seed: 13 })}
108|b:norm hr:bob,o top:long,y,r bot:trousers,k hat:headset on:card,r,CREW in:R,252,.9,0,30 p:show m:grit
109|b:norm top:puffer,w hat:hood,w bot:shorts,y sh:o p:hands m:shout & b:round top:puffer,w hat:hood,w bot:shorts,y sh:o p:both m:blank & b:tall top:puffer,w hat:hood,w bot:shorts,y sh:o p:cheer m:joy |h P -7 -6 7 -6 0 -14 o; Q -6 26 -8 38 0 32 4 40 8 26 r
110|b:tall hr:one,n top:shirt,g,w,line bot:shorts,w so:g n:11 p:kick m:joy
111|b:wide hr:short,N bd:stub top:vest,s bot:trousers,B sl:w hat:hard,o in:R,218,1.6,0,20 p:show m:smile belt:n
114|b:norm hr:tail,Y top:long,r,w,dots bot:skirt,B in:R,65,1,0,30 p:show m:love |f Q -4 6 -8 12 -2 12 r_
115|b:wide hr:locks,k ${lemon} n:3 p:shrug m:dizzy
116|b:kid hr:part,T ${blue} n:0 on:pack,g p:shy m:quiver
117|b:norm hr:short,k top:puffer,w bot:trousers,W hat:astro sh:S gl:s,1.2 p:wave m:sparkle on:badge,b |f R -9 14 18 12 S 2; C -4 20 2 r_; C 4 20 2 g_
119|b:teen hr:slick,n top:shirt,l,k,line bot:shorts,k so:k on:whistle,y in:R,400,1.4,0,30 p:hold m:sparkle on:lips,n
120|b:norm hr:short,n ${red} n:2 p:hips m:doubt x:-90 & b:round hr:puff,k ${red} n:3 p:stand m:sad x:-34 & b:tall hr:bowl,o ${lemon} n:4 p:shrug m:blank x:34 & b:norm hr:buns,k ${lemon} n:5 p:hips m:sad x:90
121|b:norm hr:tail,N top:shirt,l,k,line bot:trousers,k on:paint,l,k in:R,412,1.4,0,50 p:up m:love |f Q 0 6 -6 13 0 11 6 13 r_
123|b:hunch hr:bun,W top:dress,p,w,dots bot:none on:specs in:R,130,1.5,0,20 p:both m:calm & b:hunch hr:perm,s top:dress,m,w,flowers,y bot:none on:scarf,i,w in:R,291,1.6,0,50 p:both m:smug & b:hunch hr:bob,W top:dress,r,y,tart bot:none on:square in:R,276,1.6,0,40 p:hold m:joy
124|b:belly hr:locks,n bd:full,n top:gown,R,w,band hat:crown bot:none on:cape,r on:ruff in:R,543,1,0,60 p:show m:smug
126|b:teen hr:messy,o top:gown,B,y,stars bot:none hat:wizard,B in:R,299,1.6,20,10 p:show m:fear
136|b:norm hr:messy,W bd:tash,W top:coat,w,m bot:trousers,N on:goggles,O in:R,312,1.4,0,30 p:up m:sparkle gl:n,1.1
139|b:tiny z:.45 hr:one,g top:shirt,g bot:shorts,G hat:feather,G,r in:R,325,1,0,10 p:wave m:joy
140|${gang(6, 'top:shirt,r bot:shorts,w so:r', { b: 'tiny', z: .5, gap: 30, p: ['run', 'cheer', 'hips'], ex: ['hat:feather,r,y', 'hat:hband,w', 'hat:beanie,r,w'], seed: 14 }).replace(/hat:hband/g, 'on:hband')}
141|${gang(6, 'top:shirt,b bot:shorts,w so:b', { b: 'tiny', z: .5, gap: 30, p: ['run2', 'fold', 'hips'], ex: ['hat:feather,b,y', 'hat:cap,b,w', 'on:hband,w'], seed: 15 })}
142|b:tiny z:.55 hr:long,W bd:long,W top:gown,p,y bot:none hat:crown on:cape,P in:R,543,.4,0,60 p:show m:angry
143|b:tiny z:.5 hr:tail,k top:coat,T,w bot:trousers,k hat:bowler,n,w in:R,28,.7,0,20 p:hold m:sparkle
145|b:hunch hr:bald,s bd:full,s top:dungaree,B,s bot:none in:R,103,1.4,0,70 p:show m:doubt
147|b:wide top:suit,k,r bot:trousers,k on:shades hat:headset p:fold m:focus & b:tall top:suit,k,r bot:trousers,k on:shades hat:headset p:back m:focus & b:wide top:suit,k,r bot:trousers,k on:shades hat:headset p:fold m:grit
148|b:hunch hr:wisp,W bd:long,W top:long,n,y,tart bot:trousers,k in:R,107,1.6,0,30 p:hold m:sleepy on:wrinkles |h J 12 2 14 18 4 4 S .8
149|b:kid hr:messy,k ${red} on:pack,b p:run m:fear on:sweat
150|b:norm hr:long,Y top:dress,r,w,zig bot:none p:wave m:smile hat:flower,r,w & b:wide hr:short,k bd:full,k top:long,g,y,hoops bot:trousers,N p:hips m:joy hat:beret,G & b:tall hr:puff,k top:gown,o,p,zig bot:none p:cheer m:joy & b:round hr:slick,k top:shirt,w,c,flowers,i bot:shorts,C on:lei p:wave m:hold & b:norm hr:buns,k top:gown,i,w,flowers,y bot:none p:both m:calm belt:r & b:norm hr:part,O top:vest,B,w bot:skirt,g p:hips m:smug
151|b:norm hr:perm,n top:long,i,w,dots bot:skirt,P on:specs in:R,107,2,0,20 p:show m:blank
153|b:teen hr:bowl,k top:shirt,c,w bot:trousers,S hat:headset on:card,b,HELP in:R,230,1,0,30 p:shrug m:calm
154|b:norm hr:spiky,O ${red} n:6 p:run2 m:dizzy
156|b:tall z:.4 hr:quiff,y ${white} n:9,k p:hands m:shout
157|b:wide z:1.9 hr:short,N top:long,y,k bot:shorts,k so:y gl:g,1.5 n:1,k p:wave m:fear
160|b:norm hr:part,k top:suit,S,b bot:trousers,S p:run m:fear & b:round hr:perm,n top:dress,o,w,dots bot:none p:run2 m:shout & b:kid hr:plaits,o top:shirt,g bot:skirt,y p:run m:joy & b:hunch hr:bun,W top:dress,p bot:none p:run2 m:grit
161|b:baby z:1.25 hr:spiky,Y top:shirt,b,w,stars bot:shorts,y p:kick m:joy
162|b:hunch hr:wisp,W top:vest,m,w sl:w bot:trousers,N in:L,11,1,0,90 p:hold m:hold on:square |t R -6 26 26 26 S 2; C 7 39 6 s; l 7 39 7 44 k 1.4
163|b:round hr:slick,k bd:tash,k top:suit,y,r bot:trousers,Y hat:top,y,r p:show m:smug |t R 18 34 22 28 w 1; t 29 52 6 r KICKS; t 29 43 6 k 3 FOR 2
164|b:tall hr:wisp,W bd:long,W top:long,g,k bot:shorts,k so:g gl:w,1.3 n:1 p:keep m:quiver
165|${gang(6, ['top:shirt,r bot:shorts,b', 'top:hoodie,g,w bot:trousers,k', 'top:dress,y,r,dots bot:none', 'top:shirt,c,w,hoops bot:shorts,n'], { b: ['kid', 'teen', 'kid', 'tiny'], gap: 48, p: ['run', 'cheer', 'hips', 'wave'], seed: 16 })}
166|b:norm hr:crest,y ${white} n:7,k on:shades p:fold m:smug & b:tall hr:quiff,k ${white} n:10,k p:hips m:smug & b:wide hr:bald,k ${white} n:4,k on:rings,y p:fold m:focus & b:norm hr:locks,Y ${white} n:8,k p:show m:smug & b:tall hr:slick,O ${white} n:1,k gl:k,1.4 p:hips m:sleepy
167|b:tall hr:slick,s bd:stub top:suit,k,Y bot:trousers,k on:shades on:chain,y in:R,222,1.4,0,30 p:hold m:smug
168|${gang(5, blue, { p: ['shrug', 'think', 'shrug', 'hips'], m: ['blank', 'doubt', 'jaw', 'blank'], gap: 62, seed: 17, num: 2 })}
169|b:round hr:short,n top:long,b,w,hoops bot:trousers,k on:scarf,b,w hat:beanie,b,w p:scared m:cry on:tears
172|b:belly hr:bald,n top:bare bot:shorts,r sh:none on:shades p:wave m:smile & b:norm hr:long,O top:vest,y bot:skirt,o hat:straw,r sh:none on:shades p:hips m:smile & b:kid hr:spiky,n top:bare bot:shorts,g sh:none p:cheer m:joy |b E 0 34 28 11 r; E 0 34 14 5 w_
173|b:belly hr:perm,S top:long,P,y bot:trousers,k hat:captain,k in:R,370,2,0,30 p:show m:calm
175|b:wide hr:short,k bd:stub top:long,S bot:trousers,k hat:police,K in:R,103,1.6,0,80 p:show m:angry belt:k
176|${gang(5, 'top:long,w,k,hoops bot:trousers,w hat:cap,w,k', { b: ['norm', 'round', 'tall', 'tiny', 'wide'], p: ['hips', 'fold', 'shrug', 'wave'], m: ['smug', 'calm', 'sad', 'joy', 'angry'], gap: 62, seed: 18, num: 41 }).replace(/n:(\d+)/g, 'n:$1,k')}
177|b:belly hr:none bd:tash,k top:long,w bot:trousers,k,checks on:apron,w,r hat:chef on:scarf,r,r in:R,569,1.6,0,30 p:up m:shout
178|b:tall hr:short,k top:long,S bot:shorts,k so:S hat:police,K on:whistle,y p:fold m:grit & b:round hr:bald,k bd:tash,k top:long,S bot:shorts,k so:S hat:police,K p:hips m:angry & b:wide hr:short,o top:long,S bot:shorts,k so:S hat:police,K gl:r,1.4 p:keep m:focus
180|b:hunch hr:messy,W bd:tash,W top:coat,w,p bot:trousers,n on:specs p:up m:sparkle |t R 14 0 10 24 h 2; R 14 0 10 11 g_ 2
181|b:round hr:perm,R top:dress,L,w,tart bot:none on:chain,w in:R,384,1.4,0,50 p:point m:shout on:lips,r
182|b:norm hr:bun,k top:long,v,w bot:trousers,P on:square on:scarf,v,w in:R,67,1.4,0,30 p:think m:calm
183|${gang(6, 'top:shirt,m,w,zig bot:shorts,M so:m', { b: 'kid', gap: 46, p: ['hips', 'cheer', 'fold', 'wave'], m: ['joy', 'grit', 'smug', 'focus'], num: 2, seed: 19 })}
184|b:round hr:perm,n top:coat,r,w bot:trousers,k in:R,147,1.2,-40,20 p:hold m:shout & b:tall hr:short,k top:puffer,B bot:trousers,n in:R,222,1.3,0,30 p:hold m:angry & b:norm hr:tail,Y top:hoodie,i,w bot:trousers,k in:R,125,1.2,0,50 p:hold m:joy & b:belly hr:wisp,N top:long,g,w,tart bot:trousers,N p:point m:shout
185|b:teen hr:bob,N top:shirt,w,b,pin bot:skirt,B on:tie,b on:specs in:R,2,1.2,0,30 in:L,179,2,20,20 p:both m:count
186|b:tall hr:part,s top:suit,B,y bot:trousers,B on:card,y,BOSS in:R,147,1.2,-40,20 p:hold m:smile & b:round hr:locks,O top:suit,I,w bot:skirt,I on:card,y,VIP in:R,36,1,0,40 p:show m:count & b:norm hr:slick,k top:suit,G,y bot:trousers,G on:card,y,OK p:back m:sleepy
187|${gang(11, ['top:shirt,r bot:shorts,b', 'top:dress,y,w,dots bot:none', 'top:long,g,w,hoops bot:trousers,n', 'top:shirt,o bot:skirt,p', 'top:hoodie,c,w bot:trousers,k'], { b: ['kid', 'baby', 'teen', 'kid', 'tiny'], per: 6, gap: 44, up: 34, p: ['wave', 'cheer', 'hips'], seed: 22 })}
188|b:norm hr:short,N ${blue} n:12 p:sit m:smile |b R -34 20 64 8 n; R -30 0 6 20 n; R 20 0 6 20 n
189|b:hunch hr:wisp,W bd:long,W ${blue} n:12 on:wrinkles p:sit m:calm |b R -34 20 64 8 n; R -30 0 6 20 n; R 20 0 6 20 n
190|b:norm hr:bob,R top:dress,m,w,flowers,y bot:none in:R,58,1.2,0,50 p:show m:love
191|b:teen hr:short,N top:shirt,o,b,band bot:trousers,b in:R,249,1.2,0,40 p:wave m:smile
192|b:norm hr:wisp,W bd:long,W top:suit,k,w,pin bot:trousers,k hat:top,k,r on:whistle,y p:back m:grit & b:norm hr:slick,s bd:tash,s top:vest,n,w sl:w bot:trousers,n hat:cap,n,N on:whistle,y p:hips m:shout & b:belly hr:part,N bd:stub top:long,r,w,line bot:trousers,r on:whistle,y p:point m:shout & b:kid hr:one,N top:long,g,w,line bot:trousers,g on:whistle,y in:R,464,.6,180,50 p:show m:shout
193|b:norm hr:bowl,n top:shirt,w,o,flowers,y bot:trousers,O on:shades p:cheer m:joy & b:norm hr:puff,k top:jacket,w,p bot:trousers,w on:chain,y p:up m:joy & b:round hr:crest,i top:hoodie,c,y bot:trousers,p on:hband,l p:cheer m:shout & b:teen hr:messy,Y top:shirt,k,r,tart bot:trousers,b hat:phones,w p:wave m:calm
194|b:belly hr:bald,n top:vest,w bot:trousers,B in:L,184,.7,0,50 hat:hard,s p:keep m:grit on:sweat
195|b:round hr:perm,O top:dress,b,w,dots bot:none on:apron,r,w in:R,115,1.3,-40,10 p:up m:angry
196|b:tall hr:slick,W top:long,k bot:trousers,k on:specs on:scarf,s,w in:R,82,1.3,0,40 p:show m:count
197|b:norm hr:part,n ${blue} n:5 p:bow m:smile x:-100 & b:tall hr:bun,k ${blue} n:8 p:bow m:calm x:-40 & b:round hr:short,o ${red} n:4 p:bow m:hold x:40 & b:norm hr:slick,k ${red} n:6 p:bow m:smile x:100
198|b:hunch hr:messy,W bd:long,W top:tunic,n,N,dots bot:trousers,N in:R,11,1,0,90 p:point m:angry on:wrinkles
199|${gang(5, 'top:long,t,n,band bot:trousers,N so:t', { hs: ['slick', 'part', 'bald', 'wisp', 'short'], hc: ['N', 'k', 'n'], p: ['fold', 'hips', 'back'], m: ['focus', 'grit', 'calm'], ex: ['bd:tash,k hat:top,k,n', 'bd:full,N', 'bd:tash,n hat:bowler,n,k', 'bd:long,k', 'bd:goat,N hat:cap,t,n'], gap: 62, seed: 23 })}
200|${gang(5, 'top:long,r,w,stripes bot:trousers,w so:r', { hs: ['slick', 'part', 'slick', 'short', 'bowl'], hc: ['k', 'n', 'N'], p: ['fold', 'hips', 'back'], m: ['focus', 'smile', 'smug'], ex: ['hat:cap,r,w', 'bd:tash,k', '', 'hat:cap,r,w', 'bd:stub'], gap: 62, seed: 24, num: 2 })}
201|${gang(9, plain, { b: ['norm', 'tall', 'round', 'kid', 'hunch', 'wide'], per: 5, gap: 60, up: 40, seed: 25, p: ['stand', 'hips', 'wave', 'cheer'] })}
202|b:wide hr:puff,O bd:full,O top:long,m,k bot:shorts,k so:m gl:n,1.6 n:7 p:keep m:focus
203|b:hunch hr:perm,W top:coat,n,w bot:trousers,k on:specs in:R,421,1.3,0,30 p:hold m:sparkle on:bowtie,G
204|b:norm hr:slick,k top:suit,c,p bot:trousers,c on:shades on:chain,y in:L,376,1.6,0,40 in:R,178,1.2,0,30 p:hold m:smug
205|b:belly hr:slick,k bd:tash,k top:suit,w,y bot:trousers,w hat:top,w,y on:chain,y p:hips m:smug & b:tall hr:quiff,W top:gown,Y,w,stars bot:none on:chain,w on:rings,w p:hold m:smug on:lips,r & b:kid hr:part,Y top:suit,B,r bot:shorts,B so:w p:fold m:smug
206|b:tall hr:bald,s bd:goat,s top:suit,B,g bot:trousers,B on:specs in:R,136,1.1,0,30 p:up m:angry
207|b:kid hr:puff,k ${school[0]} p:wave m:joy & b:kid hr:tail,o ${school[1]} p:hips m:smug & b:kid hr:bowl,Y ${school[0]} on:specs p:both m:fear & b:kid hr:buns,k ${school[1]} p:cheer m:joy
208|b:teen hr:quiff,N top:jacket,k,w bot:trousers,B on:shades p:hips m:smug in:R,142,1.4,0,20
209|b:round hr:bun,n top:dress,n,w,tart bot:none hat:mob,w in:R,455,1,0,60 p:show m:smile & b:norm hr:short,O bd:full,O top:vest,G,w sl:w bot:trousers,n hat:straw,r in:R,551,1.1,0,50 p:show m:calm & b:kid hr:bowl,T top:tunic,t,n bot:trousers,n p:wave m:joy
210|b:tall hr:slick,k bd:goat,k top:suit,P,k bot:trousers,k on:monocle hat:top,P,k p:hands m:smug
212|b:round hr:bun,s top:dress,r,w,dots bot:none hat:hairnet,w on:apron,w,y in:R,255,1.6,0,50 p:show m:smile
214|b:norm hr:none bd:tash,n top:jacket,n,w bot:trousers,T hat:pilot,n on:scarf,w,W p:salute m:joy
215|b:hunch hr:wisp,W top:vest,b,w sl:w bot:trousers,S on:specs p:up m:joy |t R 12 -2 20 26 w 1; B 22 14 6; L 32 11 44 20 N 2
216|b:norm hr:part,n top:suit,S,r bot:trousers,S p:stand m:sleepy & b:round hr:perm,k top:dress,g,w bot:none on:bag,n p:hips m:angry & b:tall hr:long,Y top:long,p,w,hoops bot:trousers,k in:R,376,1.5,0,40 p:hold m:blank & b:kid hr:messy,o top:shirt,y bot:shorts,b p:shy m:cry & b:hunch hr:wisp,W top:long,n bot:trousers,k in:R,11,1,0,90 p:hold m:sleepy & b:belly hr:bald,k top:shirt,r,w,hoops bot:trousers,B p:back m:doubt & b:norm hr:tail,k top:coat,o,w bot:trousers,k p:think m:blank
217|b:kid hr:bowl,n top:shirt,c,w bot:shorts,B p:scared m:quiver on:sweat |b {shake 1 1; q -30 60 -34 50 -30 40 k 1.4; q 30 60 34 50 30 40 k 1.4; }
218|b:norm hr:slick,S top:shirt,l,k,line bot:shorts,k so:k on:square p:sit m:sleepy |b R -20 36 40 6 b 3; L -16 0 -16 34 S 3; L 16 0 16 34 S 3 |t R 6 -14 60 5 n 1; L 12 -40 12 -14 N 3; L 60 -40 60 -14 N 3; R 20 -9 26 16 w 1; T 33 -1 9 r +4
219|b:belly hr:slick,k top:suit,K,r,pin bot:trousers,K in:R,178,1.4,0,30 p:hips m:angry on:bowtie,r
222|b:wide hr:none bd:tash,o top:coat,y,k,band bot:trousers,Y hat:fire,r sh:k in:R,297,1.2,0,70 p:show m:focus
223|b:wide hr:quiff,O ${blue} n:1 p:hips m:smug on:medal,r
225|b:round hr:short,o bd:tash,o top:shirt,w,i,stripes bot:trousers,w on:bowtie,i hat:tie,i,w in:R,552,2,0,20 p:show m:joy
226|b:hunch hr:perm,W top:coat,m,w,shut bot:none hat:mob,i in:R,455,1,0,70 p:hold m:calm on:scarf,y,w on:wrinkles
227|b:belly hr:slick,k bd:tash,k top:shirt,w,r,stripes bot:trousers,k on:apron,r,w hat:visor,w,r p:show m:joy |t Q 14 40 20 46 42 42 44 34 20 34 T; Q 14 43 28 48 46 41 O 3
228|b:norm hr:part,n top:suit,k,w bot:trousers,k on:bowtie,k in:R,457,1.6,0,30 p:shrug m:blank on:specs
229|b:belly hr:wisp,s top:long,B,y,tart bot:trousers,n p:sit m:sleepy on:specs |b R -26 30 52 60 r 6; R -34 20 12 34 R 4; R 22 20 12 34 R 4 |h T 30 20 9 b Z; T 40 32 13 b Z
230|b:norm hr:long,n bd:long,n ${green} n:8 p:hips m:focus
231|b:tall hr:bald,k bd:long,k top:gown,o,y,band bot:none p:both m:calm on:ropes sh:none |f C 0 24 0.1 k
232|b:baby hr:one,k top:gown,w bot:none m:sleepy sh:none p:hold z:1.1 & b:norm hr:tail,n top:tunic,c,w bot:trousers,c on:mask,w hat:hairnet,c p:cheer m:sparkle x:70
233|b:round hr:locks,k top:gown,P,y,stars bot:none hat:band on:hband,y on:rings,y on:chain,y p:both m:sparkle |t C 0 26 12 #d9c9ffcc; l -10 12 10 12 y 5
235|b:norm hr:buns,n top:shirt,r,w,hearts bot:skirt,k on:apron,g,r in:R,112,1.4,0,20 p:hold m:joy on:cheeks
236|b:norm hr:part,k top:long,b,w,hoops bot:trousers,k on:scarf,b,w p:cheer m:shout & b:hunch hr:wisp,W top:long,r,w,hoops bot:trousers,k on:scarf,r,w in:L,11,1,0,90 p:point m:angry & b:kid hr:plaits,O top:dress,y,b,dots bot:none hat:beanie,b,w p:cheer m:joy & b:round hr:bald,n top:shirt,g,w,hoops bot:trousers,n in:R,137,1.4,0,40 p:hold m:sleepy
237|b:teen hr:short,o top:shirt,r,y,line bot:trousers,k hat:cap,y,r in:R,149,1.6,0,40 p:show m:joy |t R -30 14 60 18 y 3; T 0 23 11 r PIES; l -26 30 -10 60 k 2; l 26 30 10 60 k 2
241|b:norm hr:tail,O top:puffer,o bot:trousers,B on:pack,g hat:beanie,m,w on:goggles,k in:R,478,1.4,0,20 p:hold m:grit sh:N
242|b:norm hr:short,k top:puffer,r,w bot:trousers,k hat:hard,r p:run m:focus on:badge,w & b:tall hr:tail,n top:puffer,r,w bot:trousers,k hat:hard,r in:R,477,.6,0,50 p:run2 m:focus on:badge,w & b:wide hr:short,o top:puffer,r,w bot:trousers,k hat:hard,r in:R,83,1.5,0,30 p:hold m:shout on:badge,w
243|b:tall hr:long,W top:coat,k,w bot:trousers,k on:bowtie,w p:both m:sparkle |t I 484 44 -92 3.2
250|b:belly hr:bald,s bd:tash,s top:dungaree,B,c bot:none hat:cap,b,B in:R,306,1.1,0,80 p:show m:sleepy
251|${gang(6, 'top:shirt,O,w,hoops bot:shorts,k so:O', { b: ['norm', 'tall', 'round', 'wide'], p: ['hips', 'fold', 'back'], m: ['doubt', 'focus', 'grit'], gap: 58, seed: 26, num: 2 })}
253|b:round hr:messy,s top:coat,n,y bot:trousers,G hat:cowboy,n,r on:chain,y in:R,500,1.3,0,30 p:show m:smug
254|b:norm hr:part,k bd:tash,k top:long,w,r,sash bot:shorts,w so:r n:10,k p:hips m:calm sh:N
255|b:teen hr:bob,n top:shirt,g,w bot:trousers,k on:apron,g,y on:card,w,HI in:R,504,.9,-50,30 p:hold m:smile
256|${gang(5, 'top:shirt,b,w,line bot:shorts,w so:b', { b: ['hunch', 'belly', 'hunch', 'round', 'tall'], hs: ['wisp', 'bald', 'wisp', 'bald', 'perm'], hc: ['W', 's'], p: ['kick', 'hips', 'back', 'run'], m: ['grit', 'joy', 'pain', 'focus'], ex: ['bd:long,W', 'bd:tash,W', 'on:specs', 'bd:full,s', ''], gap: 66, seed: 27, num: 60 })}
257|b:teen hr:one,n ${blue} n:11 p:cheer m:joy & b:wide hr:short,N top:long,y,k bot:shorts,k so:y gl:g,1.5 n:1,k p:both m:fear & b:teen hr:tail,o ${blue} n:7 on:pencil p:hips m:smug & b:norm hr:puff,k ${blue} n:4 p:hips m:joy & b:round hr:crest,r ${blue} n:5 p:wave m:smile & b:tall hr:bowl,T ${blue} n:8 p:back m:blank
259|b:tall hr:slick,k top:suit,k,r bot:trousers,k on:cape,R on:fangs on:bowtie,r sk:#e8ecf4 p:hands m:smug
263|b:hunch hr:long,s top:gown,k,P,band bot:none hat:wizard,k on:nose,g in:R,306,1.1,0,60 sk:#a8d88a p:show m:smug on:wrinkles
266|b:norm hr:none top:puffer,s bot:trousers,s sk:#c9d6e8 p:wave m:sparkle sh:S on:bolt |h L -8 18 -14 34 S 2; L 8 18 14 34 S 2; C -14 36 4 y; C 14 36 4 y
267|b:kid z:1.9 hr:messy,n top:shirt,r,w,stars bot:shorts,b p:hips m:joy & b:kid z:1.7 hr:plaits,Y top:dress,g,w,dots bot:none p:cheer m:sparkle & b:baby z:2 hr:one,k top:shirt,y bot:shorts,w p:wave m:joy
268|b:round z:2 hr:locks,n top:dress,p,w,flowers,y bot:none on:apron,w,i p:hips m:angry
275|b:belly hr:long,k bd:long,k top:gown,Y,r,band bot:none hat:plumed,r,Y on:chain,y in:R,535,1.2,0,30 p:show m:smug
276|b:tall hr:tail,k top:shirt,r bot:trousers,k on:card,r,GUIDE p:up m:smile & b:round hr:short,s top:shirt,c,w,flowers,i bot:shorts,T hat:cap,w,g in:R,125,1.4,0,50 p:hold m:joy & b:norm hr:perm,O top:long,y,w,hoops bot:trousers,n on:shades in:R,60,1.2,0,40 p:hold m:sparkle & b:kid hr:spiky,n top:shirt,g bot:shorts,b on:pack,o p:point m:joy |t L 36 0 36 20 N 1.6
277|b:round hr:none top:puffer,w bot:none sk:w hat:cloud sh:W n:7,c p:kick m:joy sl:w |b C -20 60 14 w; C 20 60 14 w; C 0 50 16 w
278|b:wide hr:messy,y bd:full,y top:long,S,y,zig bot:shorts,B so:y on:whistle,y in:R,540,1.2,0,30 sk:#a9c4ff p:up m:angry hat:cloud
281|b:norm hr:part,n top:coat,s,w bot:trousers,k in:R,266,1.2,0,40 p:walk m:blank
282|b:tall hr:none top:tunic,r,y,band bot:trousers,k hat:knight,y in:R,543,1.2,0,50 p:show m:focus belt:y
283|b:hunch hr:bob,s top:vest,P,w sl:w bot:skirt,k on:specs in:R,13,1.4,0,50 p:both m:count |f l -10 40 -12 6 y 3; l 10 40 12 4 y 3
284|b:wide hr:short,T bd:full,T top:dungaree,b,r,tart bot:none hat:straw,r in:R,551,1.2,0,60 p:show m:joy
285|b:round hr:slick,k top:coat,y,k,shut bot:trousers,k hat:hood,y in:R,4,1.1,0,20 p:show m:smug
286|b:norm hr:bob,Y top:suit,I,w bot:skirt,I in:R,186,1.6,0,10 p:show m:joy |b R 34 40 60 60 c 3; {64 70; C -8 4 8 w; C 4 6 10 w; C 14 2 7 w; }
288|b:norm hr:part,k top:suit,r,w bot:trousers,r sh:w on:badge,y p:up m:joy |t t 0 -10 6 w LEFT
289|b:norm hr:part,k top:suit,b,w bot:trousers,b sh:w on:badge,y p:hands m:joy |t t 0 -10 6 w RIGHT
290|b:hunch hr:bun,s top:long,s,w,pin bot:skirt,K on:square hat:visor,G in:R,555,1.4,0,30 in:L,555,1.4,0,30 p:hands m:count
291|${gang(5, ['top:shirt,r,w,band bot:trousers,k', 'top:hoodie,r,w bot:trousers,S', 'top:dress,r,w,stars bot:none'], { b: ['norm', 'round', 'tall', 'kid', 'teen'], p: ['up', 'cheer', 'up'], m: ['shout', 'shout', 'joy', 'angry'], gap: 62, seed: 28, ex: ['in:R,176,.9,0,20', 'in:R,147,1,-40,20', 'in:R,556,.9,0,20'] })}
292|b:tall hr:quiff,N top:suit,m,y,stars bot:trousers,m on:bowtie,y in:R,28,1.6,0,20 p:hold m:joy sh:w
293|b:hunch hr:perm,v top:coat,i,w,shut bot:none on:specs in:R,555,1.4,0,30 in:L,11,.9,0,90 p:hold m:smug on:wrinkles
294|b:norm hr:messy,s bd:goat,s top:gown,k,b bot:none hat:grad on:collar,w in:R,561,1.2,0,30 p:point m:count
295|b:norm hr:long,n top:shirt,c,w,hoops bot:trousers,k p:hands m:joy y:40 & b:round hr:short,o top:long,g bot:trousers,n p:scared m:fear y:70 & b:kid hr:puff,k top:shirt,y bot:shorts,r p:cheer m:joy y:20
296|b:tall hr:slick,k bd:tash,k top:vest,k,w sl:w bot:trousers,k on:bowtie,k p:show m:smug on:apron,w,W |t E 68 66 24 4 s; {68 69 .34; Q -26 0 -30 20 -16 38 16 38 30 20 26 0 w; q 28 28 44 26 28 10 w 6; q -28 12 -42 20 -44 32 w 7; }
297|${gang(5, red, { p: ['bow', 'bow', 'hands', 'bow'], m: ['blank', 'doubt', 'blank'], gap: 64, seed: 29, num: 2 })}
298|b:belly hr:bald,n top:shirt,b,w,line bot:trousers,k on:scarf,b,w in:R,564,1.4,0,30 p:show m:angry on:tears
299|b:norm hr:tail,n top:long,o,w,dots bot:trousers,k p:fold m:doubt on:rings,y
300|b:kid hr:part,k top:suit,k,r bot:trousers,k on:square in:R,564,1.2,0,30 p:up m:smug
301|${gang(4, 'top:long,w,r bot:trousers,k on:apron,w,y hat:chef', { b: ['belly', 'norm', 'tall', 'round'], p: ['show', 'hips', 'cheer'], m: ['joy', 'smile', 'hold'], gap: 66, seed: 30, ex: ['in:R,569,1.4,0,30', 'in:R,536,1.4,0,20'] })}
302|${gang(4, 'top:long,t,g,dots bot:trousers,N on:apron,s,n hat:chef', { b: ['norm', 'round', 'tall', 'teen'], p: ['shrug', 'scared', 'show'], m: ['dizzy', 'fear', 'blank', 'pain'], gap: 66, seed: 31, ex: ['in:R,567,1.4,0,20', 'on:mask,c', 'in:R,115,1.2,40,10'] })}
303|b:belly hr:short,W bd:full,W top:shirt,o,y,flowers bot:shorts,B hat:captain on:ribbon,r,CHIEF p:hips m:joy
305|b:round hr:slick,s bd:tash,s top:suit,B,y bot:trousers,B hat:top,k,y on:chain,y on:ribbon,r,MAYOR p:hands m:hold
306|b:wide hr:short,k top:dungaree,S,b bot:none hat:hard,y on:goggles,o in:R,312,1.4,0,20 p:up m:focus
307|b:belly hr:bald,k top:shirt,s,w bot:shorts,n p:wide m:calm |b R -44 14 88 10 b 4; R -44 0 6 14 k; R 38 0 6 14 k
308|b:wide hr:short,k bd:stub top:long,S,k,band bot:trousers,k p:fold m:grit & b:wide hr:bun,s top:dress,S,k,band bot:none p:fold m:angry & b:wide z:.7 hr:crest,k top:long,S,k,band bot:shorts,k p:keep m:grit
309|b:norm hr:quiff,O top:shirt,r,y,zig bot:shorts,r p:run m:joy & b:tall hr:tail,O top:dress,r,y,zig bot:none p:run2 m:shout & b:kid hr:spiky,O top:shirt,r,y,zig bot:shorts,r p:kick m:joy
310|b:norm hr:part,n top:long,l,k bot:trousers,G gl:g,1.4 p:keep m:focus & b:round hr:perm,n top:dress,l,k,dots bot:none gl:i,1.4 p:keep m:smile & b:kid hr:bowl,n top:long,l,k bot:shorts,G gl:o,1.5 p:keep m:joy
311|b:norm hr:slick,N top:suit,b,w bot:trousers,b p:show m:calm & b:norm hr:bob,N top:dress,b,w,diag bot:none p:show m:calm & b:kid hr:bowl,N top:shirt,b,w,diag bot:shorts,b p:show m:joy
312|b:norm hr:messy,s top:coat,n,w,shut bot:trousers,n on:blanket,t p:sit m:sleepy & b:hunch hr:bun,s top:long,n,t,tart bot:skirt,N in:R,58,.8,0,40 p:sit m:calm & b:kid hr:short,n top:shirt,t bot:shorts,N p:sit m:quiver |b R -30 20 60 8 T; L -24 0 -24 20 N 3; L 24 0 24 20 N 3
313|b:norm hr:slick,k bd:tash,k top:long,G,y,line bot:trousers,G hat:captain,G on:badge,y in:R,42,1.8,0,30 p:up m:focus
314|b:norm hr:part,n top:suit,r,w bot:trousers,k on:ribbon,w,LEFT p:show m:smug & b:norm hr:part,n top:suit,g,w bot:trousers,k on:ribbon,w,RIGHT p:show m:smug
315|b:norm hr:crest,n ${red} n:9 p:wide m:pain |t l -50 -70 50 -70 #00000000 1
`;
