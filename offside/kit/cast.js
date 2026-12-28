// The eight of the main cast, their other clothes, the building blocks of the townspeople, and the kits of the clubs.
export const CAST = `
001|b:teen hr:one,n top:shirt,b,w,line bot:shorts,w so:b n:11 m:smile
003|b:wide hr:short,N top:long,y,k bot:shorts,k so:y gl:g,1.5 n:1,k m:quiver p:both
004|b:teen hr:tail,o top:shirt,b,w,line bot:shorts,w so:b n:7 on:pencil on:freckles m:smug p:hips
005|b:tall hr:quiff,y top:shirt,w,Y,sash bot:shorts,w so:Y n:9,k m:smug p:hips
006|b:belly hr:wisp,s bd:tash,s hat:cap,g,w top:long,g,w,line bot:trousers,g sh:w on:whistle,s in:R,198,.9,180,60 p:show m:shout
007|b:norm hr:slick,N top:shirt,l,k,line bot:shorts,k so:k on:whistle,s on:lips,n in:R,286,1,-6,30 p:hold m:focus
008|b:hunch hr:bun,W top:dress,p,v,flowers,y on:specs on:scarf,r,w on:wrinkles in:R,147,1,-40,20 p:show m:joy sh:N`;
export const OUTFITS = `
001|1|top:long,c,w,stars bot:trousers,c sh:none hat:night,c m:sleepy p:show in:R,46,1,0,30 n:
002|1|top:suit,B,r bot:shorts,S so:w on:pack,r sh:k n: p:wave
003|1|top:coat,y,k,shut hat:hood,y sh:r so:r n: p:show in:R,4,1,0,10 bot:trousers,b
004|1|top:puffer,r hat:beanie,b,w on:scarf,g,w bot:trousers,B sh:N n: p:both
005|1|top:suit,k,r bot:trousers,k on:bowtie,r hr:part,n n: p:hips m:blush
006|1|top:robe,w,c sh:none hat:towel,w bot:none n: so: in:R,397,1,0,30 p:show
007|1|top:bare bot:shorts,o,w sh:none hat:swim,r on:goggles,k so: n: p:show in:R,171,.8,0,50
008|1|top:dungaree,b,r hat:straw,g sh:N n: p:show in:R,551,1,0,40
009|3|top:puffer,o hat:beanie,y,k on:scarf,y,k n: p:both m:fear
010|3|on:apron,w,r hat:chef top:long,y,k n: p:show in:R,569,1,0,30 gl:o,1.4 m:smile
011|3|top:armour,w hat:knight,r n: gl:g,1.5 m:fear on:ropes|f R -22 -2 44 26 w 9; l 0 -2 0 24 x 1; R -21 26 42 22 v 9; l 0 26 0 48 x 1
012|3|top:long,m,w,pin bot:trousers,m sh:none hat:night,m n: gl: so: m:sleepy p:show in:R,180,1,30,40
013|4|top:coat,w,b bot:trousers,k on:goggles,S on:pens n: p:show in:R,510,1,0,30
014|4|top:coat,T,n,shut hat:deer bot:trousers,N n: p:hold in:R,146,1,0,60 m:doubt
015|4|top:puffer,m hat:beanie,o,w on:scarf,p,w bot:trousers,P n: p:both m:smile
016|5|top:robe,P,y sh:none bot:trousers,P n: so: p:hips m:smug|f T -8 32 7 y B
017|5|top:suit,w,Y bot:trousers,w sh:w n: p:show in:R,144,1,0,30 m:smug
018|5|top:jacket,k,w bot:trousers,B on:shades n: p:fold m:smug sh:N
019|6|top:coat,y,k,shut hat:hood,y in:R,4,1,180,60 n: m:joy sh:g on:|f T 0 20 6 k BACK; H -9 -14 18 8 3
020|6|top:puffer,G hat:beanie,w,r on:scarf,r,w n: p:both m:shout in:
021|7|top:gown,k hat:wig on:collar,w n: p:show in:R,50,1,0,30 m:focus bot:none
022|7|top:long,w,b,stripes bot:trousers,w,b hat:night,b sh:none on:whistle,s n: m:sleepy so: p:show in:R,389,1,0,20
023|8|top:dress,c,i,flowers,y on:scarf,y,w hat:straw,i on:specs p:show in:R,384,1,0,60 m:smile
024|8|top:shirt,b,w,line bot:shorts,w so:b n:99 on:specs on:hband,r on: sh:k p:kick m:grit in:`;
const HEAD = 'top:shirt,b bot:shorts,w so:b';
export const MODULES = `
001|b:tall hr:short,N ${HEAD}
002|b:round hr:short,k ${HEAD}
003|b:wide hr:short,n ${HEAD}
004|b:hunch hr:wisp,s ${HEAD}
005|b:kid hr:messy,n ${HEAD}
006|b:baby hr:one,n top:shirt,b bot:shorts,w m:joy
007|b:belly hr:bald,N ${HEAD}
008|b:longarm hr:short,k ${HEAD}
009|b:shortleg hr:short,o ${HEAD}
010|b:teen hr:part,n ${HEAD}
011|b:teen hr:spiky,n ${HEAD}
012|b:teen hr:puff,k ${HEAD}
013|b:teen hr:tail,n ${HEAD}
014|b:teen hr:bob,N ${HEAD}
015|b:teen hr:buns,k ${HEAD}
016|b:teen hr:crest,r ${HEAD}
017|b:teen hr:part,Y ${HEAD}
018|b:teen hr:long,o ${HEAD}
019|b:norm hr:bald,N ${HEAD}
020|b:hunch hr:bun,W ${HEAD} on:wrinkles
021|b:wide hr:short,N bd:full,N ${HEAD}
022|b:norm hr:short,k bd:tash,k ${HEAD}
023|b:teen hr:messy,T ${HEAD}
024|b:teen hr:locks,N ${HEAD}
025|b:teen hr:part,k on:specs ${HEAD}
026|b:teen hr:slick,k on:shades ${HEAD}
027|b:teen hat:beanie,r,w ${HEAD}
028|b:teen hr:short,n hat:cap,r,R ${HEAD}
029|b:teen hr:bob,o on:scarf,r,w ${HEAD}
030|b:teen hr:short,N hat:phones,r ${HEAD}
031|b:teen hr:part,n on:bowtie,r top:shirt,w bot:shorts,K
032|b:teen hr:tail,k on:pack,r ${HEAD} p:back
033|b:teen hr:short,k on:mask,c ${HEAD}
034|b:teen hr:puff,N on:hband,r ${HEAD}`;
const K = 'b:norm hr:short,N p:hips m:focus';
export const KITS = `
001|${K} top:shirt,b,w,stripes bot:shorts,w so:b n:10
002|${K} top:shirt,w,Y,sash bot:shorts,w so:Y n:9,k
003|${K} top:shirt,n,N,band sl:N bot:shorts,N so:n n:4
004|${K} top:shirt,y,g,line bot:shorts,g so:y n:8
005|${K} top:shirt,s,S,hoops bot:shorts,S so:s n:5,k
006|${K} top:shirt,g,l,half sl:g bot:shorts,G so:l n:6
007|${K} top:shirt,o,w,hoops bot:shorts,n so:o n:3
008|${K} top:shirt,p,y,zig bot:shorts,P so:y n:7
009|${K} top:shirt,B,c,stars bot:shorts,B so:c n:2
010|${K} top:shirt,O,y,band bot:shorts,O so:y n:12
011|${K} top:shirt,i,w,dots bot:shorts,I so:i n:16
012|${K} top:shirt,w,k,checks sl:k bot:shorts,k so:w n:14,k
013|${K} top:shirt,r,w,dots bot:shorts,r so:w n:13
014|${K} top:shirt,m,w,zig bot:shorts,M so:m n:15
015|${K} top:shirt,w,w,rainbow sl:r sl2:p bot:shorts,w so:y n:17
016|${K} top:shirt,k,S,pin bot:shorts,k so:k n:18,y
017|${K} top:shirt,w,c,sash sl:c bot:shorts,c so:w n:19,B
018|${K} top:shirt,r,r,fade,y sl:r bot:shorts,R so:o n:20
019|${K} top:shirt,G,L,leaves bot:shorts,G so:L n:21
020|${K} top:shirt,t,n,band bot:shorts,T so:t n:22
021|${K} top:shirt,b,r,half sl:b sl2:r bot:shorts,w so:w n:23
022|${K} top:shirt,c,B,diag bot:shorts,B so:c n:24
023|${K} top:shirt,M,t,teapot bot:shorts,t so:M
024|${K} top:shirt,w,y,quart,y sl:g sl2:i bot:shorts,o so:c n:25,k`;
