"""Hard-tier teaching screens for AP Physics 1: how to plan a problem of several steps.

For each skill: the plan for its hard questions, then a worked example in numbered steps that
ends with a check, and a third screen where the hard tier uses an idea the card does not teach.
g = 10 m/s², as in the questions. Every number is worked out again in
tools/tests/test_hard_lessons_science.py.
"""
from .hard_lessons import screen

HARD = {
    "motion_1d": [
        screen("Plan: cut the motion into stages",
               "Hard motion questions join two stages or two objects. The formulas hold only while the acceleration is constant, so cut the motion wherever it changes. Then find what the pieces share: the speed at the join between two stages, or the place and time at which two objects meet.",
               ["Sketch velocity against time first. The area under the line is the distance.",
                "Two stages: call the speed at the join v. Write both distances with v, then add them.",
                "Two objects: use one clock for both. One that starts 3 s late has moved for t − 3. Set the positions equal.",
                "Common slip: equal speeds where the question means equal positions."]),
        screen("Worked example: three stages",
               "An elevator starts from rest and speeds up at 1.5 m/s² for 4 s. It moves at a steady speed for 5 s, then slows at a constant rate and stops 3 s later. How far does it travel, and what is the size of its acceleration as it stops?",
               ["The top speed is the join: it ends stage 1 and begins stage 3.",
                "With constant acceleration the average speed of a stage is halfway between its first and last speeds."],
               "1. Speed at the join: v = 1.5(4) = 6 m/s.\n"
               "2. Speeding up: average 3 m/s for 4 s, 12 m.\n"
               "3. Steady: 6(5) = 30 m.\n"
               "4. Slowing: average 3 m/s for 3 s, 9 m. The acceleration has size 6 ÷ 3 = 2 m/s².\n"
               "5. Total: 12 + 30 + 9 = 51 m.\n"
               "6. Check: 51 m in 12 s is 4.25 m/s on average, less than the top speed of 6 m/s."),
        screen("When a graph has unusual axes",
               "A graph may plot v² against x, or x against t². Find the formula that joins the two quantities and write it as y = (slope)(x-axis quantity) + (intercept). What stands in the place of the slope is what the slope measures.",
               ["v² = v₀² + 2ax. On v² against x, the slope is 2a, not a, and the intercept is v₀².",
                "From rest, x = ½at². On x against t², the slope is ½a.",
                "To keep a braking distance the same: d = v²/(2a), so 5 times the v needs 25 times the a."]),
    ],
    "motion_2d": [
        screen("Plan: two columns, one time",
               "Make a horizontal column and a vertical column, and put every number in one of them. Only the time belongs to both. Find it in the column that has enough numbers and carry it to the other. For a wall that is the horizontal column. For a landing it is the vertical one.",
               ["Horizontal: x = vₓt. Vertical, with up positive: y = v_y t − ½gt².",
                "Wall or target: find the time to reach it, then the height at that time. Compare that height with the wall.",
                "Launched from something moving: the ball keeps the velocity its launcher had at that moment.",
                "To keep the range off a table the same: x = v√(2h/g), so 1/5 of the v needs 25 times the h."]),
        screen("Worked example: from the edge of a cliff",
               "A ball is kicked from the edge of a cliff at 25 m/s, 37° above the horizontal. The sea is 20 m below. There is no air resistance. How far from the foot of the cliff does the ball hit the water? (sin 37° = 0.6, cos 37° = 0.8) Use g = 10 m/s².",
               ["The ball ends below its start, so y = −20 m. Losing that minus sign is the usual mistake.",
                "One equation covers the way up and the way down. There is no need to split the flight at the top."],
               "1. Split the velocity: vₓ = 25(0.8) = 20 m/s, v_y = 25(0.6) = 15 m/s.\n"
               "2. Vertical column: −20 = 15t − 5t².\n"
               "3. Divide by 5 and move everything to one side: t² − 3t − 4 = 0. So t = 4 s. The other root, −1 s, is before the kick.\n"
               "4. Horizontal column: x = 20(4) = 80 m.\n"
               "5. Check the height at 4 s: 15(4) − 5(16) = 60 − 80 = −20 m, which is sea level."),
        screen("Which mistake makes the result too big?",
               "Some questions give a formula used in a lab and ask what a mistake does to the result. Find the measured quantity that the mistake changes, and decide whether it was recorded too large or too small. Then see where it sits in the formula: on top or underneath.",
               ["Launch speed from v = x√(g/(2h)): x is on top. Record x too long, and v comes out too large.",
                "h is underneath. Record h too large, and v comes out too small.",
                "Something measured correctly, or not in the formula at all, causes no error."]),
    ],
    "newtons_laws": [
        screen("Plan: the whole system, then one part",
               "Draw a loop around everything that moves together. Only forces that cross the loop count, and they give the shared acceleration. Then draw a smaller loop around one object. Now the string or the contact force crosses the loop, and Newton's second law gives its size.",
               ["For the second loop choose the object with the fewest forces on it.",
                "Someone who pulls on a rope that holds them up: count the rope sections above the loop. Two sections lift with 2T.",
                "A scale reads the push N, not the weight. With up positive, N − mg = ma.",
                "To keep the acceleration the same: a = F/m, so 5 times the mass needs 5 times the force."]),
        screen("Worked example: two ropes",
               "A rope lifts a 3 kg crate. A second rope hangs from that crate and holds a 2 kg crate below it. The upper rope pulls with 60 N. Find the acceleration and the tension in the lower rope. Use g = 10 m/s².",
               ["The lower rope is inside the first loop, so it does not appear in the first equation.",
                "The lower tension is not 20 N: that would only hold the lower crate at rest or at a steady speed."],
               "1. Loop around both crates: 60 − 50 = 5a, so a = 2 m/s² upward.\n"
               "2. Loop around the lower crate: the rope pulls up with T and gravity pulls down with 20 N.\n"
               "3. T − 20 = 2(2), so T = 24 N.\n"
               "4. Check with the upper crate, which has not been used yet: 60 − 30 − 24 = 6 N, and ma = 3(2) = 6 N."),
    ],
    "friction_inclines": [
        screen("Plan: tilt the axes, then find N",
               "Friction depends on the normal force, so find N before anything else. Draw the forces, turn the axes along the surface, and balance the direction into the surface. N equals mg only on level ground with no slanted push or pull.",
               ["Ramp: N = mg cos θ. Level ground, pull at an angle above it: N = mg − F sin θ. A push downward adds F sin θ.",
                "Friction points against the slide, or against the slide that is about to happen. Decide the direction first.",
                "Only when it is just about to slip is static friction equal to μₛN. Otherwise it is as large as needed.",
                "To keep a sliding distance the same: d = v²/(2μg), so 5 times the speed needs 25 times the μ."]),
        screen("Worked example: smallest and largest push",
               "A 10 kg box is at rest on a ramp at 37°. The coefficient of static friction is 0.5. A push F acts up along the ramp. What are the smallest and the largest F for which the box stays at rest? (sin 37° = 0.6, cos 37° = 0.8) Use g = 10 m/s².",
               ["The two limits differ only in the direction of friction.",
                "Smallest push: the box is about to slide down. Largest push: it is about to slide up."],
               "1. The weight is 100 N. Along the ramp: 100(0.6) = 60 N, downward. Into the ramp: 100(0.8) = 80 N, so N = 80 N.\n"
               "2. Static friction can be at most 0.5(80) = 40 N.\n"
               "3. Smallest F: friction points up the ramp. F + 40 = 60, so F = 20 N.\n"
               "4. Largest F: friction points down the ramp. F = 60 + 40 = 100 N.\n"
               "5. Check: halfway between them, at 60 N, the push alone balances gravity and no friction is needed."),
    ],
    "circular_gravity": [
        screen("Plan: which forces point to the center?",
               "Moving in a circle does not add a new force. Draw the real forces, mark the center, and split each force into a part toward the center and a part across it. The parts toward the center add up to mv²/r. If the circle is level, the vertical parts must balance.",
               ["Bottom of a swing: T − mg = mv²/r. Top of a loop: T + mg = mv²/r.",
                "Speed not given? Get v² from energy first, v² = 2gh for a drop h. Then use it at that point of the circle.",
                "Slanted string or bank: write both equations and divide one by the other. The mass cancels.",
                "To keep the pull of gravity the same: F = Gm₁m₂/r², so 25 times one mass needs 5 times the distance."]),
        screen("Worked example: the bottom of a swing",
               "A 40 kg child on a swing with ropes 4 m long starts from rest at a point 0.8 m above the lowest point. With what force does the seat push up on the child at the lowest point? Use g = 10 m/s².",
               ["Two laws are needed: energy for the speed, then Newton's second law for the force.",
                "At the lowest point the center is straight up, so the net force is upward even though the motion is level."],
               "1. Energy: v² = 2gh = 2(10)(0.8) = 16 m²/s².\n"
               "2. Net force needed toward the center: mv²/r = 40(16)/4 = 160 N.\n"
               "3. The push N acts up and the weight, 400 N, acts down: N − 400 = 160.\n"
               "4. N = 560 N.\n"
               "5. Check: N must be larger than the weight, because the path curves upward. In symbols N = mg(1 + 2h/r) = 400(1.4) = 560 N."),
        screen("Reading a banked curve",
               "On a banked road the normal force leans toward the inside of the curve. At one speed its inward part is exactly mv²/r, and no friction is needed. At any other speed, friction along the slope makes up the difference.",
               ["That speed is v = √(rg tan θ). It is the same for a truck and a motorcycle.",
                "Faster: more inward force is needed. The car would slide up and out, so friction points down the slope.",
                "Slower: the car would slide down and in, so friction points up the slope."]),
    ],
    "work_power": [
        screen("Plan: list every force and its distance",
               "Write one line before any numbers: starting kinetic energy + work done by each force = final kinetic energy. Take the forces one at a time, each with its own distance and its own sign. Everything is then known except the one thing that is asked for.",
               ["Slanted pull: only F cos θ does work along the motion.",
                "Graph of K against position: the slope is the net force. Where the pull has stopped, the slope is friction alone.",
                "Steady speed: the engine's power is all the resisting forces × v, plus mg × the height gained each second.",
                "Common slip: counting a push for the whole trip when it acts for only part of it."]),
        screen("Worked example: a push, then a slide",
               "A 4 kg box moves at 3 m/s when someone begins to push it forward with 24 N. The push lasts for 5 m of level floor and then ends. The coefficient of kinetic friction is 0.3. How far does the box slide after the push ends? Use g = 10 m/s².",
               ["Friction acts for the whole trip. The push acts for the first 5 m only.",
                "The box already has kinetic energy when the push begins."],
               "1. At the start: K = ½(4)(3)² = 18 J.\n"
               "2. Friction: 0.3(4)(10) = 12 N.\n"
               "3. During the push the net work is (24 − 12)(5) = 60 J, so K = 18 + 60 = 78 J.\n"
               "4. After it only friction acts: 12d = 78, so d = 6.5 m.\n"
               "5. Check over the whole trip: friction takes 12(5 + 6.5) = 138 J. The box began with 18 J and the push gave 24(5) = 120 J, which is 138 J."),
    ],
    "energy_conservation": [
        screen("Plan: pick two moments",
               "Choose a start and an end where you know the most, often where something is at rest. At each moment list every form of energy: kinetic, gravitational, spring. If the end has less, friction took the difference. Speeds in between do not matter.",
               ["Drop onto a spring: at the lowest point the speed is zero. The object has fallen the gap plus the compression.",
                "Loop: use energy for v² at the top. Staying on the track there needs v² of at least gr.",
                "Rough patch: each crossing costs μmgd, in either direction. Divide the energy by that cost.",
                "To keep the launch height the same: h = kx²/(2mg), so 5 times the compression needs 1/25 of the k."]),
        screen("Worked example: spring, floor, ramp",
               "A 2 kg block is held against a spring (k = 800 N/m) that is compressed 0.2 m. Let go, it slides over 2 m of rough level floor, where the coefficient of kinetic friction is 0.3, and then up a smooth ramp. How high does it rise? Use g = 10 m/s².",
               ["Start: the block held at rest. End: the highest point, again at rest. No speed is needed.",
                "A common slip is to use kx for the energy of the spring. It is ½kx²."],
               "1. Energy at the start: ½(800)(0.2)² = 16 J, all in the spring.\n"
               "2. Friction: 0.3(2)(10) = 6 N over 2 m takes 12 J.\n"
               "3. Left for the ramp: 16 − 12 = 4 J.\n"
               "4. mgh = 4, so h = 4 ÷ 20 = 0.2 m.\n"
               "5. Check: with no friction h would be 16 ÷ 20 = 0.8 m. Friction took 3/4 of the energy, and 0.2 m is 1/4 of 0.8 m."),
    ],
    "impulse_momentum": [
        screen("Plan: change in momentum, then force",
               "Questions about hits, jets and catches go through momentum. Choose a positive direction, write mv before and after with signs, and subtract. Only then bring in time: the average net force × Δt, or the area under the force–time graph, equals that change.",
               ["Bounce: the velocity changes sign, so the two speeds add.",
                "A stream of hits: average force = change for one hit × number of hits each second.",
                "A triangle on a force–time graph has area ½ × time × peak, so the peak is twice the average force.",
                "No outside push (a raft, ice): total momentum stays zero, and the center of mass does not move."]),
        screen("Worked example: a bounce on the floor",
               "A 0.4 kg ball falls from rest from a height of 1.8 m, bounces, and rises to 0.8 m. It touches the floor for 0.02 s. What average force does the floor exert on it? Use g = 10 m/s².",
               ["Impulse gives the net force. The floor's push is the net force plus the weight.",
                "To keep the stopping force the same: F = mv/Δt, so 5 times the speed needs 1/5 of the mass."],
               "1. Landing: v² = 2(10)(1.8) = 36, so 6 m/s down.\n"
               "2. Leaving: v² = 2(10)(0.8) = 16, so 4 m/s up.\n"
               "3. With up positive, Δp = 0.4(4 − (−6)) = 4 kg·m/s.\n"
               "4. Net force: 4 ÷ 0.02 = 200 N upward.\n"
               "5. F − 4 = 200, since the weight is 4 N. F = 204 N.\n"
               "6. Check: using 4 − 6 in step 3 would give a change downward, but the floor pushes up."),
    ],
    "collisions": [
        screen("Plan: before, during, after",
               "Cut the story at the hit. During the hit only momentum is safe to use, because some kinetic energy may be lost. Before and after it, energy or friction links a speed to a height or a distance. The speed just after the hit belongs to both parts.",
               ["Slide after a crash: V² = 2μgd. Swing up after a hit: V² = 2gh. Find V, then work back through the hit.",
                "Crash at a right angle: write east and north momentum separately. Their ratio is the direction of the wreck.",
                "Elastic or not? Add up ½mv² before and after. Momentum alone cannot tell you.",
                "To keep the final speed the same: V ≈ mv/M, so 5 times the heavy mass needs 5 times the speed."]),
        screen("Worked example: stick, then squeeze a spring",
               "On a level track without friction, a 3 kg cart moving at 4 m/s hits a 1 kg cart at rest and sticks to it. Together they run into a spring (k = 400 N/m). By how much do they compress it?",
               ["Two events, two laws: momentum for the hit, energy for the spring.",
                "Setting the first cart's 24 J equal to the spring energy skips the loss in the hit."],
               "1. The hit: 3(4) = (3 + 1)V, so V = 3 m/s.\n"
               "2. Kinetic energy just after it: ½(4)(3)² = 18 J.\n"
               "3. The spring stores all of it: 18 = ½(400)x², so x² = 0.09 and x = 0.3 m.\n"
               "4. Check: before the hit there were ½(3)(4)² = 24 J, so 6 J was lost. Sticking must lose some energy, never gain it."),
    ],
    "torque_equilibrium": [
        screen("Plan: choose the pivot to hide a force",
               "Draw the beam with each force at the point where it acts. Put the pivot where an unknown force acts that you do not need, and that force drops out. Then set clockwise torques equal to counterclockwise torques. For a second unknown, balance the vertical forces.",
               ["The weight of a uniform beam acts at its middle. Measure every distance from the pivot, not from the end.",
                "About to tip: the far support carries nothing, and the beam turns about the near one.",
                "Cable at an angle: only T sin θ turns the beam, so its torque is T sin θ × distance.",
                "To keep the push the same: F = Wd/L, so a push 5 times as far out balances 5 times the d."]),
        screen("Worked example: a beam that sticks out",
               "A uniform beam 8 m long weighs 300 N. It rests on a support at its left end and on another 6 m from the left end. A 150 N box stands at the right end. How large is the upward force of each support?",
               ["There are two unknown forces. A pivot at one support leaves only the other.",
                "Distances from the left end: beam's middle 4 m, second support 6 m, box 8 m."],
               "1. Pivot at the left support, so its force has no torque.\n"
               "2. Clockwise: 300(4) + 150(8) = 1,200 + 1,200 = 2,400 N·m.\n"
               "3. Counterclockwise: R(6) = 2,400, so R = 400 N.\n"
               "4. Vertical forces: left support = 300 + 150 − 400 = 50 N.\n"
               "5. Check about the other support: 50(6) + 150(2) = 600 N·m clockwise, 300(2) = 600 N·m counterclockwise."),
    ],
    "rotational_dynamics": [
        screen("Plan: one equation for each object",
               "A string around a wheel joins a straight motion to a turning one. Write F_net = ma for the block, τ_net = Iα for the wheel, and a = rα for the string. Three equations hold the three unknowns a, α and T. Put T from one into the other.",
               ["T is less than mg when the block speeds up downward: T = m(g − a).",
                "A pulley with mass needs a net torque, so the tensions on its two sides differ: (T₂ − T₁)R = Iα.",
                "Rod let go from level: add up weight × distance from the pivot, and add up the rotational inertias.",
                "To keep α the same for two masses on a rod: α = τ/(2mr²), so 5 times the r needs 1/25 of each mass."]),
        screen("Worked example: a block turns a wheel",
               "A 3 kg block hangs from a light string wound around a wheel of radius 0.2 m with rotational inertia 0.08 kg·m². The wheel turns without friction. The block is let go. Find its acceleration and the tension. Use g = 10 m/s².",
               ["Do not start with T = 30 N. If that were true, the block would not accelerate.",
                "Write every equation before you put any of them together."],
               "1. Block: 30 − T = 3a.\n"
               "2. Wheel: T(0.2) = 0.08α.\n"
               "3. String: α = a/0.2 = 5a. Put it in step 2: T = 0.08(5a) ÷ 0.2 = 2a.\n"
               "4. Put that in step 1: 30 = 5a. So a = 6 m/s² and T = 12 N.\n"
               "5. Check: a is less than g and T is less than 30 N, as they must be. The torque is 12(0.2) = 2.4 N·m, and Iα = 0.08(30) = 2.4 N·m."),
    ],
    "rotational_energy": [
        screen("Plan: one speed for every piece",
               "When something rolls, unwinds or swings, write the energy at the start and at the end. At the end each piece gets its term: ½mv² if it travels, ½Iω² if it turns, both if it rolls. Use v = rω to replace every ω, so that a single speed is left.",
               ["Rolling with I = βMR²: gh = ½v²(1 + β). Solve for β to name the shape.",
                "Balls on a swinging rod share one ω. Each has its own v = rω and its own drop in height.",
                "The mass and radius of a rolling object cancel. Its shape, through β, is what matters.",
                "To keep the energy of a flywheel the same: K = ½Iω², so 5 times the ω needs 1/25 of the I."]),
        screen("Worked example: a pulley with mass",
               "Blocks of 5 kg and 3 kg hang from a light string over a pulley, a uniform disk of 4 kg (I = ½MR²) that turns freely. The string does not slip. They are let go from rest. How fast do the blocks move after the 5 kg block has dropped 1 m? Use g = 10 m/s².",
               ["Three things move, so there are three kinetic energies with one shared v.",
                "“Conservation of energy” alone is not an explanation. Say which energy became which."],
               "1. The 5 kg block loses 5(10)(1) = 50 J and the 3 kg block gains 3(10)(1) = 30 J. That leaves 20 J for motion.\n"
               "2. Pulley: ½Iω² = ½(½)(4)R²(v/R)² = v². The radius cancels.\n"
               "3. Blocks: ½(5)v² + ½(3)v² = 4v².\n"
               "4. 20 = 4v² + v² = 5v², so v = 2 m/s.\n"
               "5. Check: with a light pulley, 20 = 4v² gives 2.2 m/s. A heavy one must be slower."),
    ],
    "angular_momentum_orbits": [
        screen("Plan: is L conserved? Is K?",
               "Ask two questions. Does anything outside exert a torque about the axis? If not, L is the same before and after. Does anything rub or stick? Then kinetic energy is lost although L is not. Find the new ω or v from L first, and only then the energies.",
               ["Something lands on a turning disk: add its I. A small object at distance r has I = mr².",
                "With L fixed, K = L²/(2I). Twice the I leaves half of the K.",
                "Ellipse: rv is the same at the nearest and the farthest point. What K loses there, U gains.",
                "To keep an orbital speed the same: v = √(GM/r), so 5 times the M needs 5 times the r."]),
        screen("Worked example: jumping on",
               "A merry-go-round of radius 2 m with rotational inertia 180 kg·m² is at rest. A 30 kg child runs at 5 m/s along a line that just touches its edge, and jumps on at the edge. How fast does it turn, and how much kinetic energy is lost?",
               ["Someone moving in a straight line has L = mvr about the axis, with r the closest distance of that line.",
                "The jump is a sticking collision, so do not set the kinetic energies equal."],
               "1. L before: 30(5)(2) = 300 kg·m²/s.\n"
               "2. I after: 180 + 30(2)² = 300 kg·m².\n"
               "3. L is conserved: 300ω = 300, so ω = 1 rad/s.\n"
               "4. K before: ½(30)(5)² = 375 J. K after: ½(300)(1)² = 150 J. The jump loses 225 J.\n"
               "5. Check: the child now moves at rω = 2 m/s, slower than 5 m/s, because the heavy ride had to be set turning."),
        screen("Energy in a circular orbit",
               "In a circular orbit gravity supplies mv²/r, and that fixes the kinetic energy: K = GMm/(2r). The potential energy is −GMm/r, twice as large and negative. Added together, the total is −GMm/(2r): as large as K, with a minus sign.",
               ["For every circular orbit U = −2K, and the total energy is −K.",
                "A larger orbit has less K but more total energy, so energy must be added to reach it.",
                "To escape, the total must rise to zero. In a circular orbit that takes one more K."]),
    ],
    "shm_period": [
        screen("Plan: square the period",
               "The quantity you want is under a square root, so square the formula: T² = 4π²m/k for a spring and T² = 4π²L/g for a pendulum. Then write the two cases as a ratio. Whatever did not change cancels, and you never need its value.",
               ["Mass means everything that moves on the spring, including the tray or the hook.",
                "Another planet: the pendulum's period changes, the spring's does not.",
                "Swings in a fixed time go as 1/T. A shorter period means more swings.",
                "For a straight line, plot T² and not T. The slope of T² against m is 4π²/k."]),
        screen("Worked example: the mass of the cart",
               "A cart held by a spring rolls back and forth on a level track with a period of 0.8 s. With a 0.9 kg block fixed on top the period is 1.0 s. What is the mass of the cart, and what is the spring constant?",
               ["Two unknowns, two periods. Dividing the equations removes k.",
                "Common slip: taking the ratio of the periods and forgetting to square it."],
               "1. Squares of the periods: 0.64 s² and 1.00 s².\n"
               "2. T² is proportional to the mass: (m + 0.9)/m = 1.00 ÷ 0.64 = 1.5625.\n"
               "3. So 0.9/m = 0.5625, and m = 1.6 kg.\n"
               "4. k = 4π²m/T² = 4π²(1.6) ÷ 0.64 = 98.7 N/m.\n"
               "5. Check with the block on: 4π²(1.6 + 0.9) ÷ 1.00 = 98.7 N/m, the same spring."),
        screen("Errors in a pendulum lab",
               "In g = 4π²L/T² the length is on top and the period is underneath, squared. Decide which of the two a mistake changes, and whether the value recorded is too large or too small. A 2% error in T changes g by about 4%.",
               ["L recorded too long: g comes out too large.",
                "T recorded too long, for example with fewer swings counted than took place: g comes out too small.",
                "The mass of the ball is not in the formula. Changing it changes nothing."]),
    ],
    "shm_energy": [
        screen("Plan: share out one total",
               "Without friction the total, ½kA², stays the same. At a distance x from equilibrium the spring holds ½kx² and the rest is kinetic. Compare x with A: the spring's share is (x/A)². Take a square root only at the end, when you turn a kinetic energy into a speed.",
               ["At x = A/3 the spring holds 1/9 and the motion 8/9, so v is √(8/9) of the greatest speed.",
                "Something drops on at equilibrium: momentum gives the new speed, and the new K = ½kA² gives the new A.",
                "A block riding on top slips first at the ends. There a = kA ÷ (total mass), and friction allows at most μg.",
                "To keep the total energy the same: E = ½kA², so 5 times the A needs 1/25 of the k."]),
        screen("Worked example: speed partway",
               "A 0.5 kg block on a spring (k = 200 N/m) slides on a table without friction. It is pulled 0.10 m from equilibrium and let go. How fast is it moving when it is 0.06 m from equilibrium?",
               ["Two moments: let go at x = 0.10 m, where v = 0, and passing x = 0.06 m.",
                "The answer is not 40% of the greatest speed. Energy goes as the square of x."],
               "1. Total: ½(200)(0.10)² = 1.0 J.\n"
               "2. In the spring at 0.06 m: ½(200)(0.06)² = 0.36 J.\n"
               "3. Kinetic: 1.0 − 0.36 = 0.64 J.\n"
               "4. ½(0.5)v² = 0.64, so v² = 2.56 and v = 1.6 m/s.\n"
               "5. Check: at equilibrium ½(0.5)v² = 1.0 gives 2.0 m/s. The share 0.64 is kinetic, √0.64 = 0.8, and 0.8(2.0) = 1.6 m/s."),
    ],
    "pressure_buoyancy": [
        screen("Plan: the fluid first, then the forces",
               "Find the buoyant force from the fluid: its density × the volume under the surface × g. Then draw the object with its weight, the buoyant force and any string or scale, and balance them. A scale reading in air minus the reading in a liquid is the buoyant force.",
               ["Raft about to go under: all of it is submerged. The load it can carry = water pushed aside − its own mass.",
                "The same object under two liquids: V is the same, so the buoyant forces are in the ratio of the densities.",
                "U-tube: go to the level where the liquids meet. The pressure there is the same in both arms.",
                "To keep the buoyant force the same: F = ρVg, so 5 times the ρ needs 1/5 of the V."]),
        screen("Worked example: what is the stone made of?",
               "A geologist ties a stone to a spring scale. It weighs 12 N in air. Lowered until it is completely under water, still on the scale, it seems to weigh 7.5 N. How dense is the stone? (Water: 1,000 kg/m³.) Use g = 10 m/s².",
               ["The link between the two readings and the density is the volume, and the buoyant force gives it.",
                "The scale in water reads the weight minus the buoyant force. It is not the buoyant force."],
               "1. Buoyant force: 12 − 7.5 = 4.5 N.\n"
               "2. Volume: 4.5 = 1,000(V)(10), so V = 0.00045 m³.\n"
               "3. Mass: 12 ÷ 10 = 1.2 kg.\n"
               "4. Density: 1.2 ÷ 0.00045 = 2,667, or about 2,670 kg/m³.\n"
               "5. Check: the stone weighs 12 ÷ 4.5 = 2.67 times the water it pushes aside, so its density is 2.67 times that of water. It is denser than water, and it does sink."),
    ],
    "fluid_flow": [
        screen("Plan: continuity, then Bernoulli",
               "Many hard questions need two laws, in this order. Continuity gives the missing speed from the areas. Bernoulli then turns the speeds and the heights into a pressure. Name two points in the water, and write both sides of the equation before you put in numbers.",
               ["Area goes as the diameter squared: 1/5 of the diameter is 1/25 of the area and 25 times the speed.",
                "Open to the air: the pressure is atmospheric. The surface of a wide tank hardly moves, so v ≈ 0 there.",
                "Water that leaves sideways is a projectile. Depth below the surface sets its speed, height above the ground its time.",
                "To keep the speed the same: v = Q/A, so 5 times the diameter needs 25 times the Q."]),
        screen("Worked example: down to a wider pipe",
               "Water moves at 3 m/s through a pipe with an area of 4 cm², where the pressure is 150 kPa. The pipe then runs down 2 m to a section with an area of 12 cm². What is the pressure there? (The density of water is 1,000 kg/m³.) Use g = 10 m/s².",
               ["Work in pascals and change to kPa at the end: ½ρv² with these units is in pascals.",
                "Two things change the pressure here, the speed and the height. Find each one separately."],
               "1. Continuity: 4(3) = 12v, so v = 1 m/s.\n"
               "2. Slower water: ½(1,000)(3² − 1²) = 4,000 Pa more.\n"
               "3. Lower down: 1,000(10)(2) = 20,000 Pa more.\n"
               "4. P = 150 + 4 + 20 = 174 kPa.\n"
               "5. Check the signs: pressure is higher where the water is slower and where it is lower. Both are true of the second point, so the answer must be above 150 kPa."),
    ],
}
