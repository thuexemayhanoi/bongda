"""Linking commentary for the quiet spells between recorded events.
It only ever describes ordinary passing, pressing and tackling, never a shot, save, corner, foul or card,
because those would be invented facts. Slots: T/O team in and out of possession; gk d d2 m m2 f f2 for T; od om of for O.
"""
START = """{gk} rolls it out to {d}.
{gk} takes his time, then finds {d}.
{d} brings it out of defence for {T}.
{d} to {d2}, no hurry at all.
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
On the ball now, {d}{nd} in no hurry.""".split("\n")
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
It comes to {f2}{nf2} and he has a man to beat.""".split("\n")
END = """But {od} reads it and steps in.
{od} gets a foot in. Good defending.
Too long. That runs through to the goalkeeper.
{od} is strong, and he shepherds it out.
And {om} tracks back to win it.
He cannot find a way through, and {T} turn round and start again.
Cut out by {od}, who has had a very tidy game so far.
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
{om} was there again. He is everywhere.
It comes to nothing, but you can feel them growing.""".split("\n")
REM = """I like how {m} always knows where he is going before the ball arrives.
{f} is not getting much service. He may have to come and find it.
{od} is talking all the time. You can see his arms going.
Watch the space behind {od}. That is where I would play it.
It is a chess match at the moment. Everyone is waiting for somebody to move.
{T} are passing it well, but they are passing it in front of {O}, not behind them.
The first pass forward is always the hardest one.
{m2} has hardly wasted a ball.
They are doubling up on {f2} every time he gets it. That is respect.
{O} are happy to sit and wait. It takes patience to break that down.
You want {f} running at people, not standing with his back to goal.
You learn a lot about a player when he does not have the ball. Look at {om} working.
The midfield is where this will be decided. It usually is.
{f2} keeps drifting inside. That leaves the whole wing open.
Nice and calm from {gk}. A nervous goalkeeper makes a nervous defence.
They keep going down that side. Somebody has seen something.
{od} against {f}. I could watch that all day.
Nobody wants to make the first mistake.
They need one pass, just one, between those two defenders.
{T} are leaving a lot of room when they lose it. That is a risk.
Good pressing. Three men, one ball, and nowhere to turn.
There is a little bit of needle between {f} and {od}. Nothing serious. Yet.
You have to move the ball quicker than that at this level.
{m} is pointing where he wants it. He is the boss in there.
{of} is on his own up there. He looks lonely.
The full back is dying to go forward. Let him go.
I would try one from distance, just to make the goalkeeper think.
Every tackle gets a cheer now.
It is all very neat. Now somebody has to be brave.
{om} is doing the dirty work. Nobody will remember it tomorrow, except his team-mates.
Look at the shape of {O}. Two lines, very close together.
That is a tired pass. They all count, though, tired or not.
{f} has gone quiet. That worries me more than when he is loud.
Simple football is the hardest football. {m2} makes it look easy.
{T} have found a rhythm here.
They are going to have to go round {O}, because they are not going through them.
You can hear every shout from the bench.
{od} has read everything so far. It is like he has seen the script.
One good run, that is all it needs. Somebody has to make it.
I love that. Head up, no panic, right pass.
{f2} is asking questions. {od} does not have all the answers.
They are only one mistake away from a real chance.
{gk} is shouting at his defenders. I think I know what he is saying.
The distances are too big. {m} and {f} are in different postcodes.
Clever. He used his body before he used his foot.
That is good covering. One goes, one stays.
When {m} has it, everybody else starts to run. That tells you something.
{O} do not mind this at all.
It is a game of small spaces now.
Somebody in that defence has done his homework on {f}.
{ref} is letting the game flow, and I like that.
{ref} is close to the play every time. He has good legs, for a referee.
{ref} has a word with both captains. Calm down, he says.
You do not envy {ref} today. Every decision, half the ground hates him.
I wonder what {coT} will tell them at the next break.
{coO} will be happy with that shape. It is exactly what he wanted.
{coT} has picked this team to attack. So attack.
{stad}. If you play here on a day like this, you tell your grandchildren.""".split("\n")
CTX = {
"lead_early":["{L} have the goal, and now they can wait and hit on the break.","{L} look a different team with a goal in the bag.","How do {B} react? The next ten minutes will tell us a lot.","{B} have not lost their heads. That is a good sign.","It is a dangerous score, this. One goal changes everything."],
"lead_late":["{B} are running out of time, and they know it.","{L} are in no hurry over anything now.","Look at the {LA} bench. Nobody is sitting down.","{B} have to throw bodies forward. What have they got to lose?","Every clearance gets a roar from the {LA} fans.","{B} need something special, and they need it soon.","{L} are dropping deeper and deeper. That is always a risk.","The clock is the best defender {L} have got."],
"level_late":["You can feel it. One goal wins this now.","Nobody wants to be the man who makes the mistake.","Legs are heavy, and the pitch looks twice as big.","This is where the big players put their hand up.","Do you stick or do you twist? Both coaches are thinking the same thing.","It is so quiet for a second, and then so loud."],
"level_early":["It is still finely balanced.","Neither side has really taken hold of it.","There is a long way to go, and you can see that nobody wants to rush."],
"extra":["Some of them are running on memory now.","There are players with cramp all over the pitch.","This is not about tactics any more. This is about heart.","Whoever has something left will win this.","Socks down, shirts out. That is what extra time looks like.","Every sprint costs double now."],
"heat":["It is so hot down there. Every stoppage, they run for water.","The heat is doing as much marking as the defenders."],
"altitude":["You breathe twice up here to get half the air.","At this altitude the ball flies, so you hit it a little softer than you think."],
"rain":["The ball is holding up in the wet. You have to hit every pass twice as hard.","Everybody is soaked, and nobody cares.","Look at the spray come off the ball."],
"paper":["The ball has just stopped on a pile of paper. You do not practise that.","They will be sweeping this pitch until Christmas."],
"night":["The floodlights, the noise, the colour. This is why you play.","What a night for it."],
"sun":["That sun is right in the goalkeeper's eyes at one end."],
}
