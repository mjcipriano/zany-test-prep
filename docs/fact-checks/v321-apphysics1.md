# AP Physics 1, round v3.21: what was looked up

28 December 2026. Everything below was opened on that day. Entries of `content/reviews/log/apphysics1.jsonl` point here.

## The official outline

"AP Physics 1: Algebra-Based Course and Exam Description", V.1 (© 2026 College Board; the Fall 2024 framework),
<https://apcentral.collegeboard.org/media/pdf/ap-physics-1-course-and-exam-description.pdf>, and its clarifications,
`ap-physics-1-course-and-exam-description-clarifications.pdf`. The 43 topic titles in `content/coverage/apphysics1.json`
and all 293 "essential knowledge" statements were read in the text of the file (pypdf; formulas in the text layer are
garbled, so they were read by their words, not by their layout).

What the course leaves out, and what was changed or avoided because of it:

| The document says | In the app |
|---|---|
| Relative motion only in one dimension (1.4, boundary) | A boat crossing a river and a plane in a cross wind were shipped as questions and as a card. They are now a hike in three legs, a ball at a later moment, and a swimmer going up and down a river |
| Banked curves in numbers only where no friction is needed; with friction in words (2.9) | `bank_for_a_speed`, `truck-on-a-bank` use the speed that needs no friction |
| Kepler's first and second laws are not expected (2.9) | None asked. The third law is asked for circles (2.9.B.1) |
| Tension in a rope with mass only in words (2.3) | `hanging-chain` |
| Collisions in two dimensions: set the equations up, do not solve a pair of them (4.3) | `two_directions` asks for the equations, or for one unknown, or for two pieces that stick |
| At most five particles for a center of mass or a rotational inertia (2.1, 5.4) | `balance_point` has three, `four-axes` has a rod with no number |
| Rolling while slipping only in words (6.5) | The questions written by hand have no numbers. `slipping_graph` only has the student read where v and Rω meet; numbers are used after that, when it rolls |
| g is about 10 N/kg (2.6.B.2) | As before, every question says which value to use |

## Facts about the world in the questions

| Claim | What the page says | Page |
|---|---|---|
| g: Moon 1.6, Mars 3.7, Venus 8.9, Titan 1.4 N/kg | Moon 0.1657 g, Mars 0.379 g, Venus 0.905 g, Titan 0.138 g: with 9.81, 1.63, 3.72, 8.88 and 1.35. Titan's own page has 1.352 m/s² | en.wikipedia.org "Surface gravity", "Titan (moon)" |
| Jupiter was a choice of planet to stand on | It has no solid surface; replaced by Titan | same, and general knowledge |
| Orbits of Io, Europa, Ganymede, Callisto: 422, 671, 1,070, 1,883 thousand km; 1.77, 3.55, 7.16, 16.7 days | Semi-major axes 421,800, 671,100, 1,070,400, 1,882,700 km; periods 1.769, 3.551, 7.155, 16.689 days | en.wikipedia.org "Galilean moons" |
| A space station circles 400 km above the ground; gravity there is still about nine tenths as strong | "The station orbits at an altitude of about 400 km"; "Gravity at the altitude of the ISS is approximately 90% as strong as on Earth's surface" | en.wikipedia.org "International Space Station" |
| Density: aluminum 2.7, steel 7.8, brass 8.6, glass 2.5 g/cm³ | 2,700, mild steel 7,850, 8,600, 2,500 kg/m³ | en.wikipedia.org "Density", table "Densities of common materials" |
| Escape speed does not depend on the mass or the direction of what is launched | "it is independent of direction"; for small objects the mass of the object makes a negligible contribution; v = √(2GM/r) | en.wikipedia.org "Escape velocity" |
| An observer in a closed cabin cannot tell gravity from an acceleration | Statement 2.6.C.4 of the course document | as above |

## An explanation that was false

`physics_gen.py` asked why a sheet of paper rises when one blows over the top of it and gave Bernoulli's equation as the
reason ("faster air has a lower pressure"). en.wikipedia.org "Bernoulli's principle", section "Blowing over a piece of
paper", with the papers it cites: neither blowing over nor blowing under the paper is a demonstration of Bernoulli's
principle, because the blown air and the still air are not one stream; the paper rises as the air follows its curve. The
question is gone. In its place: a cork tied down in a jar of water that falls freely.

## Not looked up

* The formulas themselves (kinematics, Hooke's law, Bernoulli, rotational inertia of common shapes and so on). They were
  compared with the wording of the course document where its text layer is readable, and are otherwise from memory. Every
  computed key was worked out a second time from the printed question (`tools/tests/test_topics_physics.py`,
  `test_physics_figures.py`, `test_hard_science.py`, `test_ap_reason.py`), which tests the arithmetic and the reading, not
  the law.
* The hydraulic lift, and the speeds, sizes and masses of everyday things (a runner at most 9 m/s, a cart, a loop of a
  roller coaster). Chosen from general knowledge so that nothing is impossible.
