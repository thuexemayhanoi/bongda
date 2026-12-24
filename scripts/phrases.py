"""Linking commentary for the quiet spells between recorded events.
It only ever describes ordinary passing, pressing and tackling, never a shot, save, corner, foul or card,
because those would be invented facts. It never gives a real referee or coach words or actions that are not on record.
Slots: T/O team in and out of possession; gk d d2 m m2 f f2 for T; od om of for O; L/B team leading and behind.

A line may start with conditions, joined by &, before a bar:  "level&early| text".  See cond() in build_scripts.py.
  nil no goal yet · level · lead · one / two+ the lead · fresh a goal in the last 8 minutes · early to 30' · on after 20' · mid 20' to 70' · late after 70'
  open before 60' or T not behind · T_ok/O_ok not behind · T_up/O_up leading · T_dn/O_dn behind · T_clean/O_clean no goal let in
  f_dry/f2_dry has not scored · f_long on since the start and 25' gone · break a break is still to come · leather old ball · nosub before 1970
  busy five cards or more on record · not50 leaves out 1950, when a draw was enough for Brazil · pens a shoot-out is possible
A line with no slot in it sounds the same every time, so build_scripts.py uses it in four videos at most.
"""
START = """{gk} rolls it out to {d}.
open| {gk} takes his time, then finds {d}.
{d} brings it out of defence for {T}.
open| {d} to {d2}, no hurry at all.
{T} start again from the back, with {d}.
A long throw from {gk}, and {m} is on to it.
{m} drops deep to collect it.
{d} looks up, and he has options.
{T} have it, and {m} wants it to feet.
Now {T} build, through {m}.
{d2}, on the ball, inside his own half.
A simple ball from {d} into {m}.
{m} picks it up in the centre circle.
Won back by {m}, and {T} can go again.
{d} steps in front of {of} and takes it off him.
Here come {T}. {m} leads them out.
{d} plays it short to {m}.
{T} keep it. {d}, {m}, back to {d}.
{gk} goes long this time, looking for {f}.
A throw-in to {T}, taken quickly by {d}.
{m} asks for it, and {d2} gives it to him.
{T} on the ball. {m2} is the one who makes them tick.
{d} carries it over the halfway line, and nobody stops him.
{m2} turns on the ball, that is nicely done.
Loose ball, and it is {m2} who gets there.
{om} gives it away, straight to {m}.
{d2} heads it down to {m}.
{T} win it in midfield, {m2} with a good strong tackle.
{d} chests it down and plays it simple.
{m} and {m2}, the two of them, passing it round {om}.
{m}{nm} wants it, and he gets it.
open| On the ball now, {d}{nd} in no hurry.
{gk} with a short one, and {d2} has time.
{T} work it out from the left, {d} to {m2}.
{d2} takes a touch and has a look around.
{om} tries to turn, and {m2} takes it away from him.
Back it goes to {gk}, and he starts the whole thing again.
{m2} comes all the way back to get it.
{d}, a few steps forward, and a few more.
It breaks to {m}, and he is off.
{of} loses it, and {d} is there to tidy up.
{d2} reads the long ball and gets there first.
{T} again. {m2} has it.
Nicely stepped in by {d2}, and {T} have it back.
{gk} throws it, flat and quick, to {d2}.
{d} finds {m2}, between two men.
A header from {d}, and it drops for {m}.
{m} with his back to play. He turns, and he is away from {om}.
{T}, patient. {d} to {gk}, and out again to {d2}.
{d2}{nd2} on the ball for {T}.
That is a good first touch from {m2}, and it gives him a yard.
Now {d} fancies a walk with it.
{m2} picks up the pieces for {T}.
{d2} goes past {of} as if he is not there.
{T} from the throw-in. {m} has come over to help.
A flat pass from {d2}, straight through to {m2}.
{m} takes it from {d}, and off they go.
{T} squeeze up, and {d2} wins it near the halfway line.
Straight out of {om}'s feet, and {m2} is up and running.
{gk}, to {d}, to {m}. Easy.
{O} drop off, so {d} can bring it forward.
{d} swaps it with {d2}, and looks again.
{of} chases it back to {gk}, who plays it round him.
{m2} calls for it early, and {d} listens.
It is with {m}, wide on the right, near the line.
It is with {m2}, over on the left side.
{T} break up the play, and it is {m} who comes out with the ball.
{d2} stretches, reaches it, and keeps it in.
{m} lets it run across him. Now he can see the whole pitch.
Up in the air, and {m2} gets above {om}.
{d} takes it down on his thigh. No panic.
{T} have numbers back, and {d2} starts them off.
{m2}, and he waves everybody forward.
{gk} looks long, thinks again, and gives it to {d}.
{d} to {m2}. {m2} to {d2}. {T} are happy with that.
{of} closes him down, but {d2} is out the other side.
A poor pass by {O}, and {m} says thank you.
{m} slows it all down.
{m2} speeds it all up.
{d} drives it along the ground to {f}.
{T} go from right to left, {d} to {d2}.
{m} and {om}, shoulder to shoulder, and {m} has it.
Collected by {d2}, just outside his own area.
{d2} hooks it over his shoulder to {m2}.
{m2} takes the throw himself, and gets it straight back.
{T} have won the second ball. It is {m}'s now.
{d} is allowed to come, so he comes.
{om} and {m2} both go, and {m2} comes out with it.
{gk} drops it on the toe of {m}. Lovely.
{d} heads it on, {m} runs after it.
{m} takes one touch to stop it, and one to move it.
{d2} has all the time he wants, and all the pitch in front of him.
{m} looks over both shoulders before it comes to him.
{m} takes it on the half turn, and he is facing the right way.
{d} brings it down on his thigh, and looks for {m}.
{gk} comes to the edge of his area and gathers it.
{d} points where he wants {m} to go.
{d} kills it with his first touch.
{m} has a look round first. Now he wants the ball.""".split("\n")
MID = """{m} to {m2}, and out to the wing.
He finds {f}, with his back to goal.
{f} comes short, lays it off to {m}.
Wide now, to {f2}, and he has got room.
{f2} takes on {od}.
{m2} switches it, all the way across the pitch.
A clever little pass inside, and {f} is moving.
One-two between {m} and {f}.
{f} holds it up, waits for help.
{m2} drives forward with it.
He slides it into {f2}, between the lines.
{f} pulls out to the left, and {od} has to follow.
{m} looks for the gap. Is there one?
Ball over the top for {f}.
{f2} checks back onto his other foot.
Quick feet from {f2}, he skips past {om}.
{m} plays it round the corner to {f2}.
{f} spins away from {od}.
Three passes, four passes, and {T} are moving up.
{m2} goes himself, he has a lot of grass in front of him.
{f2} down the line now, at full pace.
A lovely touch from {f}, and he is facing goal.
{m}, still {m}, he will not let go of it.
Back to {m2}, and he tries the other side.
{f} and {f2}, side by side, both asking for it.
{f2} drifts inside and nobody goes with him.
{m} floats one forward.
Now the pace goes up. {m}, {f}, {m} again.
And there is {f}{nf} on the move.
It comes to {f2}{nf2} and he has a man to beat.
{f} drops off the front, and {m} sees him.
{m2} lifts it over {om}, and {f2} is after it.
{f2} against {od}, one against one.
{f} takes it on the half turn.
A little chip from {m}, down the side of {od}.
{f2} goes outside, then inside, then outside again.
{m2} waits, and waits, and slips it to {f}.
{f} flicks it on for {f2}.
{T} have five men forward now.
{f} rolls his foot over it, and {od} does not bite.
{m} bends one round the corner, into the path of {f}.
{f2} stops, and starts, and he is half a yard clear.
Nice idea. {f} lets it run through his legs for {f2}.
{m}, on the outside, and {f2} has gone inside to make the room.
{f} backs into {od}, and keeps it.
Quick, quick, quick. {m2}, {f}, {f2}.
{m2} threads it between two of them.
{f2} has stayed out wide, and now he gets it.
{f} is on his toes, waiting for this one.
{m} carries it at {om}, straight at him.
Low into {f}, and he has company.
{f2} turns {od} one way, and goes the other.
And {T} are three against three here.
{f} wants it in behind. {m} gives it to him in front.
{m2} picks out {f2}, forty metres away.
{f} comes across, and takes {od} with him.
{f2}, a drop of the shoulder, and he is by the first man.
Still {T}. {m} to {f2}, and back.
Up to {f}, who is all on his own for the moment.
{m2} is running beyond {f}, and nobody has told {om}.
{f} waits for {m} to catch up.
Inside to {m2}. Outside to {f2}.
{f2} has {od} backing off, and backing off.
Head up from {m}, and there is a runner. It is {f}.
A heavy touch, but {f} gets it back.
{f2} knocks it past {od}, and it is a race.
{f} cushions it, first time, to {m2}.
{T} have got {O} running towards their own goal.
{m} clips it up to the head of {f}.
{f2} hugs the line, and the ball sticks to him.
Give and go. {m2} gives, {f} goes.
Around the edge of the area now, {m} to {m2}.
{f} and {od} have been doing this dance for a while.
{f2} takes three men with him, and still has it.
{T} pull them left, and then hit it right, to {f2}.
{m} disguises it, and slides it to {f}.
There is space behind {od}, and {f2} has smelled it.
{m2} takes it on the run, and does not break his stride.
{f} pins {od}, and waits for the ball.
It is bouncing, it is awkward, but {f2} has it under control.
{m} is going to try to do this on his own.
{f} leaves it for {f2}. They did not even look at each other.
{f} asks the question. Has {od} got an answer?
Here is {f2}, coming in off the wing.
{m2} steps over it, and {f} is behind him.
A dummy from {m}, and {om} goes the wrong way.
{f} drags {od} out of position, and there is a hole there now.
{T} keep coming. {m2} again.
{f2} goes both ways with his body, and {od} has to guess.
{m} drags it back with his studs, and turns.
{f} takes it on his chest with {od} behind him.
{f} puts his body between {od} and the ball.
{m} plays it with the outside of his foot, in to {f}.
{f2} slows down, slows down, and then changes pace.
{m2} hits it long, right across to the other side.
{f} shows for it, and spins away from {od}.
{m} lifts it over one man, down to {f2}.""".split("\n")
END = """But {od} reads it and steps in.
{od} gets a foot in. Good defending.
Too long. That runs through to the goalkeeper.
{od} is strong, and he shepherds it out.
And {om} tracks back to win it.
open| He cannot find a way through, and {T} turn round and start again.
O_clean&on| Cut out by {od}, who has had a very tidy game so far.
A yard too heavy, and the chance to attack is gone.
{od} heads it away.
It is cleared, but only as far as the halfway line.
He runs into a crowd of {OA} shirts.
Out for a throw.
Not this time. {om} gets back in time.
{od} slides, and he takes the ball, cleanly.
The pass is behind him, and the move breaks down.
{O} have everybody back. There is no way in.
He is crowded out. Three of them round him.
{om} nicks it off his toe.
That is over-hit, and he puts up a hand to say sorry.
And {od} says no thanks, and thumps it upfield.
Good idea. The pass was not as good as the idea.
He waits too long, and {od} closes the door.
{O} win it, and now it is their turn.
{od} stays on his feet, and that is why he wins it.
The defenders squeeze up, and there is nowhere to go.
The ball skids away from him and out of play.
on| {om} was there again. He is everywhere.
early| It comes to nothing, but you can feel {T} growing.
{od} has seen that one before.
{od} gets his body in the way, and that is that.
{om} slides across and pinches it.
It is a yard behind {f}, and he has to stop.
{od} makes himself big, and {T} have to go back.
Straight to {om}. He could not believe his luck.
One pass too many from {T}.
{od} turns it back to his goalkeeper, no fuss.
{om} throws a leg at it, and that is enough.
{f} is on his own in there, and three {OA} shirts come away with it.
Taken off him by {om}, and {T} are caught upfield.
{od} wins the header, and he wins it well.
That is gone. {f} throws his arms up, he wanted it sooner.
Too close to {od}, and he does not need asking twice.
{T} lose it, and look how fast {O} get men around it.
It bounces up off his shin, and {om} is on it.
{od} was favourite for that, and he gets it.
{f2} slips just as he goes to cross it, and {O} are out of trouble.
It drops to {od}, and he puts his foot through it.
And {od} waits, waits, and takes it from him.
Good covering by {om}. That could have been a problem.
{f} and {f2} go for the same ball, and neither of them gets it.
{od} puts it out for a throw. Safety first.
{om} blocks the pass, and it spins away to nobody.
He looks for {f2}. {f2} has gone the other way.
{O} mop it up, and {od} walks it out.
{od} does the simple thing, and does it well.
Nothing there for {T} this time.
It fizzles out, and {T} have to come back for it.
{od} is not a man to get past twice.
Smothered. {om} and {od}, one on each side.
Almost. {om} got the very end of his boot to it.
And it will not come down for {f}. {od} heads it clear.
{f2} lets it run too far, and {od} mops up.
{om} saw that coming from a long way off.
A touch from {od}, and the danger is over.
That one is for nobody. It rolls all the way through.
{od} sticks to him like chewing gum, and wins it in the end.
{T} want it too quickly, and it comes apart.
{O} shut the gate, with {om} the last man through it.
Well held up by {od}, until his friends arrive.
{om}, toe first, and away.
{od} takes no chances, and it goes back where it came from.
There were three to choose from, and he picked the one who was marked.
{od} keeps showing him the outside, and in the end there is no pitch left.
And that is the end of that. {od}, up and away.
{O} have it now, and {om} is asking for calm.
Not quite the weight on it, and {od} says thank you.
{f} against two. Two win.
The gap was there. It is not there any more.
{om} arrives like a train, and he gets the ball.
Turned away by {od}, and {O} can breathe.
{om} intercepts, and now {T} have to run the other way.
It is a little bit in front of {f}, and a little bit is enough.
{od} gets up early, and gets it away.
He tries to walk it through {od}. You do not walk it through {od}.
{f2} looks up, and there is nobody in the middle.
Lovely football from {T}, with nothing at the end of it.
{od} leaves a leg there, just long enough.
That is where {f} wanted it a second ago.
{od} stays on his feet, waits for it, and then puts his foot in.
{od} slides in and takes it clean.
{om} picks his pocket.
{om} reads the pass before it is played.
{od} slows him down until help arrives.
{od} goes up in the air for it, and gets there.
{od} shows him the line, and that is a dead end.""".split("\n")
REM = """on| I like how {m} always knows where he is going before the ball arrives.
f_dry&f_long| {f} is not getting much service. He may have to come and find it.
Watch the space behind {od}. That is where I would play it.
level&open| It is a chess match at the moment. Everyone is waiting for somebody to move.
O_ok| {T} are passing it well, but they are passing it in front of {O}, not behind them.
early| The first pass forward is always the hardest one.
on| {m2} has hardly wasted a ball.
They are doubling up on {f2} every time he gets it. That is respect.
O_ok| {O} are happy to sit and wait. It takes patience to break that down.
f_dry| You want {f} running at people, not standing with his back to goal.
You learn a lot about a player when he does not have the ball. Look at {om} working.
early| The midfield is where this will be decided. It usually is.
{f2} keeps drifting inside. That leaves the whole wing open.
T_clean| Nice and calm from {gk}. A nervous goalkeeper makes a nervous defence.
on| They keep going down that side. Somebody has seen something.
{od} against {f}. I could watch that all day.
nil| Nobody wants to make the first mistake.
nil| They need one pass, just one, between those two defenders.
{T} are leaving a lot of room when they lose it. That is a risk.
Good pressing. Three men, one ball, and nowhere to turn.
You have to move the ball quicker than that at this level.
{m} is pointing where he wants it. He is the boss in there.
O_ok| {of} is on his own up there. He looks lonely.
The full back is dying to go forward. Let him go.
nil&on| I would try one from distance, just to make the goalkeeper think.
O_ok| It is all very neat. Now somebody has to be brave.
{om} is doing the dirty work. Nobody will remember it tomorrow, except his team-mates.
O_ok| Look at the shape of {O}. Two lines, very close together.
late| That is a tired pass. They all count, though, tired or not.
f_dry&f_long| {f} has gone quiet. That worries me more than when he is loud.
Simple football is the hardest football. {m2} makes it look easy.
T_ok&on| {T} have found a rhythm here.
O_ok| They are going to have to go round {O}, because they are not going through them.
O_clean&on| {od} has read everything so far. It is like he has seen the script.
nil| One good run, that is all it needs. Somebody has to make it.
I love that. Head up, no panic, right pass.
{f2} is asking questions. {od} does not have all the answers.
open| The distances are too big. {m} and {f} are in different postcodes.
Clever. He used his body before he used his foot.
That is good covering. One goes, one stays.
When {m} has it, everybody else starts to run. That tells you something.
O_ok| {O} do not mind this at all.
It is a game of small spaces now.
You do not envy {ref}. Every decision, half the ground disagrees.
A match like this one, {ref} needs good legs and a thick skin.
{ref} has the best view in the ground, and the hardest job.
break| I would love to hear what {coT} says to them at the break.
T_dn| In the seat of {coT}, I would want one more man in the middle.
O_ok| In the seat of {coO}, I would be quite pleased with that shape.
{coT} has one pair of eyes, and eleven men to worry about.
early| {stad}. If you play here on a day like this, you tell your grandchildren.
{m} against {om}. Whoever wins that one, wins the middle.
{d2} is more of a midfielder than a defender when {T} have the ball.
Look how early {m2} turns his head. He has the picture before he has the ball.
{f2} likes it to his feet. Give it to him to his feet.
{od} is giving {f2} two metres. I would not give him one.
Watch {f} when he does not have it. He never stops moving.
The space is on the far side. {T} have not looked there yet.
early| Both sides are still finding out how fast the other one is.
early| First few minutes, you just want a touch. Then you feel better.
early| {f2} wants to test {od} early. I would do the same.
early| You can tell a lot from the first tackles. Nobody is hiding.
early| {T} have started on the front foot.
early&nil| It takes a while before a final starts to breathe.
early| {m2} has had plenty of the ball already. That is a good sign for {T}.
mid| {om} and {m} have run past each other about a hundred times now.
mid| This is the part of the match where your legs start asking questions.
mid| {T} are getting closer together. It helps.
mid&nil| It is not that they are playing badly. The defenders are playing well.
mid&level| The next goal is going to be a big one.
mid&level| You could not put a sheet of paper between these two.
mid&lead| {B} do not need to panic. There is time.
mid&lead| {B} need the ball, and {L} know it.
mid&lead| {L} can choose when to run now. That is a nice place to be.
nil&on| All those forwards, and still nothing.
nil&on| The defenders are winning so far. I say that as a compliment.
nil&on| The longer it stays like this, the heavier the ball gets.
nil&late| It only needs one. One bounce, one slip, one good idea.
nil| {gk} has been a spectator for a while. That is hard as well, you go cold.
level&mid| Neither of them is giving an inch.
level&late| If you have a trick left, now is the time.
level&late| {m} is still running. I do not know where he gets it from.
lead&late&T_dn| {T} are sending everybody forward. It leaves {gk} very lonely.
lead&late&T_dn| Get it into {f}, and get people around him.
lead&late&T_dn| {d} is playing as a forward now. Why not?
lead&late&T_up| {T} will keep it in the corner all night if you let them.
lead&late&T_up| Every pass sideways is a few more seconds for {T}.
lead&late| Ask anyone on the pitch, they all know exactly how long is left.
lead&late&O_up| {od} has his sleeves up. Nothing is going past him if he can help it.
lead&one| One goal is never enough. You know that, and they know that.
lead&one&late| One ball into the box, that is all it takes to change this.
lead&two+&late| {B} need two. So they need one very quickly.
lead&two+| {L} can take a few more risks now, and that makes them better.
fresh| The noise has not stopped since that goal.
fresh| Straight after a goal, that is when you switch off. Be careful.
fresh&lead| {B} have to answer. Not in one minute, but they have to answer.
fresh&T_up| Look at {T} now. Everybody wants the ball.
fresh&level| Now we have a match all over again.
fresh| You can see it in how they pass. One goal, and everything feels different.
f_dry&on| {f} just needs one to drop for him.
f_dry&on| I think {f} is one good touch away from something.
f_dry&f_long| {od} has kept {f} quiet up to now. That is not easy.
f_scored| Give {f} half a yard, and you know what happens. We have seen it.
f_scored| {f} has his goal, and he is playing like a man who wants another.
f2_scored| They are not leaving {f2} alone again. Two men, every time.
T_clean&on| {d} and {d2} have hardly put a foot wrong.
T_clean&late| {gk} has kept them out up to now. He will be counting the minutes.
O_clean&T_ok&on| {O} defend as if every ball is the last one.
busy&on| There is a bit of needle in this one. You can hear the tackles.
busy&on| I would not like to be on the end of some of these tackles.
leather| That is a leather ball. Heading it is a brave thing to do.
leather| A heavy ball and heavy boots. And still they can make it talk.
leather| When that ball gets wet it weighs a lot more. Ask anybody who has to head it.
nosub| No substitutes. If you are tired, you are tired.
nosub| You start with eleven and you finish with whoever can stand up.
nosub&on| A twisted ankle here, and you stay on and limp. That is how it is.
{T} go left, right, left, like a man looking for his keys.
You see how {f} looks over his shoulder? He knows where {od} is, all the time.
That is a brave pass. If it goes wrong, everybody blames you.
{m2} does not run much. He does not have to.
A good defender makes you do what he wants. {od} is doing that.
{om} is walking a thin line there. One bad step and {m} is gone.
{T} need more people in front of the ball.
{f} and {f2} are too close together. One man can mark them both.
{f} and {f2} understand each other. You cannot coach that.
Sometimes the best pass is the boring one.
Watch the goalkeeper's position. He is almost a defender.
{d} is a good size for this kind of match.
When {T} lose it, count how many run back. That is the real test.
You do not stop {f2} with one man. You slow him down with one man, and stop him with two.
There is a pass on there, and {m} has not seen it.
{m} saw it. Good players see it. The very good ones play it.
{od} would rather be anywhere else than one against one with {f2}.
Half of defending is talking. The other half is running.
I like the look of {T} when they play it forward early.
{O} have left one side open, and I am not sure they know.
That is a run for the team. Nobody passes to him, and he does it anyway.
{d2} has a lovely left foot, or a very lucky one.
It is funny, everybody watches the ball. Watch {m2} instead.
They talk about forwards all week. It is the {OA} midfield doing the work.
{om} wins it, gives it, and goes to win it again. That is his whole job.
A long ball is only a bad ball if nobody gets to it.
If you let {m2} turn, you are running backwards.
{f} is playing on the shoulder of {od}. Any slip, and he is in.
{T} have width. What they do not have is somebody arriving in the middle.
There, see that? {om} lets him have the ball and takes away the pass.
{f2} has tried the outside. I think he will try the inside next.
That was a pass with a message on it. The message was, run.
You can teach that turn, but you cannot teach when to do it.
{od} plays with his head. It saves his legs.
Everybody in here has an opinion about {f}. Including {od}.
You need one player who is not nervous. For {T} it is {m}.
{O} are narrow, very narrow. {f2} should have chalk on his boots.
{gk} is a long way off his line. I hope he knows what he is doing.
{T} play as if they have all afternoon to find the gap.
That is why you play with two up there. One goes short, one goes long.
Good players make time. {m2} has made himself a whole second.
{od} has got two jobs there, and only two legs.
{f} is pulling them all over the place, and somebody should use it.
It looks slow from up here. It is not slow down there.
Look at {m} before he gets it. Two looks over his shoulder. That is half the job.
on| The first touch from {f} has been lovely. It gives him a second that others do not have.
{od} does not dive in. He stands up and makes {f} think. That is good defending.
Watch how {f} uses his body. {od} can see the ball, but he cannot get to it.
A goalkeeper works all the time, even now. {gk} moves up when his team move up.
on| {om} covers for everybody. When one man steps out, he fills the hole.
It is not the trick that beats a man, it is the change of speed after it.
{m2} plays with both feet, so you never know which way he will turn.
When you lose the ball, the first five seconds matter most. Win it back, or get back.
{gk} is talking all the time. A good goalkeeper sees everything first.
Good defenders do not need to go to ground. They get there early.
The best pass is often the simple one, played a second sooner.""".split("\n")
CTX = {
"lead_early":["T_dn&fresh| {L} have the goal, and now they can wait and hit on the break.","fresh| {L} look a different team with a goal in the bag.","fresh| How do {B} react? The next ten minutes will tell us a lot.","{B} have not lost their heads. That is a good sign.","one| It is a dangerous lead, one goal. You do not know whether to attack or to hold on.","one| {B} are still in this, all the way in it."],
"lead_late":["{B} are running out of time, and they know it.","T_up| {L} are in no hurry over anything now.","The {LA} fans are looking at their watches more than the pitch.","{B} have to throw bodies forward. What have they got to lose?","Every clearance is worth a goal to {L} now.","{B} need something special, and they need it soon.","one| {L} are dropping deeper and deeper. That is always a risk.","The clock is the best defender {L} have got."],
"level_late":["not50| You can feel it. One goal wins this now.","Nobody wants to be the man who makes the mistake.","Legs are heavy, and the pitch looks twice as big.","This is where the big players put their hand up.","not50| Do you stick or do you twist? I would not like to choose.","Now the simple things get difficult.","not50| Whoever scores next may not have to score again.","You can hear them breathing from up here. Well, almost."],
"level_early":["It is still finely balanced.","Neither side has really taken hold of it.","early| There is a long way to go, and you can see that nobody wants to rush.","Nothing between them so far, on the pitch or on the board.","You would not bet on this one yet. Not with your own money.","I cannot separate these two, and I have been trying."],
"extra":["Some of them are running on memory now.","At this stage every leg on that pitch hurts.","This is not about tactics any more. This is about heart.","Whoever has something left will win this.","Socks down, shirts out. That is what extra time looks like.","Every sprint costs double now.","You do not run to the ball in extra time. You hope it comes to you.","pens&level| You can see penalties from here, if you squint.","pens&level| Somebody on each side is already thinking about a penalty.","Twenty-two tired men, and one ball that never gets tired."],
"heat":["It is so hot down there. You run once, and you think twice about running again.","The heat is doing as much marking as the defenders.","In this sun, let the ball do the running.","You lose kilos in heat like this. Kilos."],
"altitude":["You breathe twice up here to get half the air.","At this altitude the ball flies, so you hit it a little softer than you think."],
"rain":["The ball is holding up in the wet. You have to hit every pass twice as hard.","Everybody is soaked, and nobody cares.","On a pitch like this, a short pass is a gamble.","Those longer studs. You can see who can turn, and who cannot."],
"paper":["Imagine passing through all that paper. You do not practise that.","They will be sweeping this pitch until Christmas.","I have lost the ball twice in the paper. I hope the goalkeepers have not."],
"night":["The floodlights, the noise, the colour. This is why you play.","What a night for it.","There is nothing like a big match under the lights."],
"sun":["That sun is low, and it is no friend of the goalkeepers.","You put your hand up to see the ball, and you have one hand less to catch it."],
}
# Lines at the fixed points of every video. Each is used in turn, so that no two videos next to each other sound the same.
FIX = {
"kick":["The captains shake hands, the whistle goes to his lips, and here we go.","Everything is ready. The ball is on the spot. And we are off!","Eleven on one side, eleven on the other, and away we go.","No more talking. Let us play some football.","The ball is on the centre spot, the ground is on its feet, and it begins.","This is it, then. They are under way.","He looks left, he looks right, he blows. We have started.","Ninety minutes on the clock, and the first of them starts now."],
"half":["The whistle goes for half-time. {tally}.","That is half-time. {tally}.","Half-time. A chance to breathe. {tally}.","And that is the first half done. {tally}.","They go in for the break. {tally}.","Forty-five minutes gone, forty-five to play. {tally}."],
"back":["The teams are back out. Second half.","Here they come again. The second half is under way.","Everybody ready? Second half.","Back we go. Forty-five minutes left, if that is enough.","Out they come, and the ball is rolling again.","They have changed ends, and we are off again."],
"end":["The referee looks at his watch. He blows!","And there is the whistle!","That is it! The final whistle!","He puts the whistle to his mouth. It is finished!","No more time. That is the end of it!","The whistle goes, and it is all over!"],
"note":["The goals, the chances, the cards and the changes you saw all really happened. The passing in between is ours, drawn by hand, stick by stick.","Every goal, every card and every change is from the match record. The passing between them is our own, stick by stick.","What is real? The goals, the chances, the bookings, the changes. The passes in between, we drew ourselves.","A word about how we do this. The big moments follow the record of the match. The play that links them is our own.","The moments that matter are the ones that happened. The passing that joins them up is imagined, one stick man at a time."],
"out":["There are twenty-three of these matches, and every one has a story. Pick another one, and we will see you there.","That was one of twenty-three. Which one shall we play next?","Twenty-three title matches, twenty-three stories. Choose your next one.","If you liked this one, there are twenty-two more. See you at the next kick-off.","Tell us which of the twenty-three you want to see again. And thank you for watching."],
}
FIX_OLD = {"note":["The goals and the chances you saw all really happened. The passing in between is ours, drawn by hand, stick by stick.","Every goal is from the match record. The passing between them is our own, stick by stick.","What is real? The goals, the chances, the people. The passes in between, we drew ourselves."]}
