# How Simulations Alter the Human Brain

*The science of learning behind ISRD simulations*

Every simulation rests on an idea of how people learn, whether or not its designer says so. What do we now know about learning, and what should a person be asked to do on the screen because of it?

Much of the popular answer comes down to one phrase: you can rewire your brain. I think that phrase promises too much. It suggests that a determined person can change the shape and structure of the brain, or lay down major new pathways at will. The research supports something more modest, but for a designer more useful. Learning tunes the brain a person already has.

## What stays and what changes

The gross architecture of the brain, or its large-scale layout, is not ours to redesign. Tamar Makin and John Krakauer reviewed the classic cases of brain “reorganization” and argue that the cortex does not take on new functions, even after injury. Recovery and training [strengthen circuits that already exist](https://pmc.ncbi.nlm.nih.gov/articles/PMC10662956) (Makin & Krakauer, 2023). Not every neuroscientist agrees, but the argument is a serious one.

Reading is a good example. Our brains did not evolve for print, yet people can learn to read as adults. A study of literacy in India found that reading [reuses existing visual circuits](https://pmc.ncbi.nlm.nih.gov/articles/PMC6750915) without pushing out their other uses (Hervais-Adelman et al., 2019).

Small changes are real, and they add up. Trainee taxi drivers in London spend years memorizing the city’s streets. Those who qualified showed [measurable growth in the hippocampus](https://pmc.ncbi.nlm.nih.gov/articles/PMC3268356), a region important to memory, and those who failed did not (Woollett & Maguire, 2011). Some growth may also be temporary. In studies of motor skill, brain tissue [expanded early in training and then partly returned](https://pmc.ncbi.nlm.nih.gov/articles/PMC5697733) toward its starting size (Wenger et al., 2017).

## A switchboard

I find it helpful to picture an old telephone switchboard. The lines are already in place. Change a few connections, and completely different conversations become possible.

Brain imaging gives the picture some support. The brain’s networks look [much alike at rest and at work](https://pmc.ncbi.nlm.nih.gov/articles/PMC6866760), with modest shifts from task to task (Bolt et al., 2017). So learning rarely lays new lines. It changes which lines carry the call, and how strongly.

The comparison has limits. A switchboard has an operator, and it does not change with use. In the brain the traffic itself adjusts the connections, and nobody sits at the board.

## Memory, conditioning and skill

What is being tuned? Mostly memory, in the broad sense. Memory and plasticity are largely the same thing seen at two levels. A memory appears to be held in [groups of cells whose connections were strengthened](https://pmc.ncbi.nlm.nih.gov/articles/PMC7577560/) by an experience, though most of that evidence comes from mice (Josselyn & Tonegawa, 2020).

There is more than one kind of memory, and [the kinds work in parallel](https://pmc.ncbi.nlm.nih.gov/articles/PMC4355270) (Squire & Dede, 2015). Three matter most for a simulation:

- **Facts and events:** what a person can recall and explain.
- **Conditioning, or learning what leads to what:** the word calls up bells and salivating dogs, but Robert Rescorla described it as [learning the relations among events](https://appstate.edu/~steelekm/classes/psy5150/Documents/Rescorla1988.pdf) (Rescorla, 1988). The learner is building a procedural picture of how the world works.
- **Skill:** what a person can do without stopping to think. Well established complex pattern recognition and responses that produce productive behavior.

A good simulation exercises all three at once. The learner acts, sees what follows, and has something to explain afterward.

## The gap between expected and actual

If one idea connects these findings, it is prediction. In current models of conditioning, learning is driven by [the difference between what was expected and what happened](https://pubmed.ncbi.nlm.nih.gov/40102680/) (Qian et al., 2025). Something similar appears in studies of people learning facts. When learners commit to a prediction and turn out to be wrong, [the surprise helps the right answer stick](https://pmc.ncbi.nlm.nih.gov/articles/PMC8642250) (Brod, 2021).

Those are different kinds of study, one with mice and one with simple facts. Extending them to complex judgment is speculative, but it works and describes what a well designed simulation does. It lets a person predict, act, see the result, and try again.

## Practice, and what it cannot explain

Anders Ericsson gave us the most useful account of how practice should be designed. I was fortunate to meet Dr. Ericsson during my graduate studies as he was a professor at FSU, and I was able to learn from him first hand. [Deliberate practice](https://pmc.ncbi.nlm.nih.gov/articles/PMC6824411) has a clear goal, immediate feedback and repeated attempts, and it is planned by a teacher who knows the field (Ericsson & Harwell, 2019). A simulation can supply the first three. The teacher’s knowledge has to be built in by the author.

Practice is not the whole story of expertise. When his famous study of violinists was repeated, practice explained [about 26 percent of the differences between players](https://pmc.ncbi.nlm.nih.gov/articles/PMC6731745), not the 48 percent first reported (Macnamara & Maitra, 2019). Ericsson and Harwell argued that stricter definitions of practice give higher figures.

Training is also specific. Programs that promise a generally better brain show [almost no benefit beyond the tasks practiced](https://pmc.ncbi.nlm.nih.gov/articles/PMC9903001/) and close relatives of them (Gobet & Sala, 2023). So a simulation should practice the specific target thing itself, or something very near it. Learning and development teams would call this a natural limitation of transfer of training into practice.

## What this means on the screen

Each principle leads to a rule for designing the interaction. These are the rules I am working toward in ISRD’s simulations.

| What the science suggests | What the simulation should do |
| --- | --- |
| Learning follows the gap between expected and actual | Ask for a prediction before showing the result, then show the two side by side |
| People learn what leads to what | Let the simulated world answer first, soon after the action, with a cause the learner can trace |
| Practice needs one clear goal | Work on one aspect at a time, then return it to the whole task |
| Learning lasts longer when practice is [spread out over time](https://escholarship.org/uc/item/3rr6q10c) (Cepeda et al., 2006) | Bring an idea back later, in a new setting |
| Facts, associations and skills are different memories | Have the learner do it, see it, and then say why in their own words |
| Training transfers mostly to similar tasks | Make the practice resemble the real work |
| People tune the brain they have, and brains differ | Offer several routes to the same goal |

Help should also fit the learner. In a review of 145 studies, simulations had [a large average effect on complex skills](https://epub.ub.uni-muenchen.de/84298/1/0034654320933544.pdf). Examples and prompts did more for beginners, and time to reflect did more for experienced learners (Chernikova et al., 2020). My colleagues and I saw a small effect in the same direction in the 1990s, in a study of 1,276 high school students using writing software. After a guided first half of the year, students given more control did slightly better than those who stayed guided (Rowley, Miller & Carlson, 1997). Guide first, then hand over the controls.

## What we do not know yet

Most of this research concerns facts, movements and skills with clear right answers. Less is known about judgment, such as when to act and when to wait. Whether practicing judgment in short simulated cases carries over to real ones is an open question, and one that ISRD’s simulations could help to answer.

I find the modest version of the science more hopeful than the grand one. Nobody has to become a different person, or grow a different brain, to learn something difficult, or to change how their brain functions. The human brain is continually making fine adjustments to skills and memory is a stable feature that guarantees we are always learning. Simulation use, whether for serious skill and procedural knowledge acquisition or just for fun, will alter brain functions in subtle and important ways. People begin with what they have. A well-designed experience can help them make new conversations in our existing neural pathways possible.

## References

Bolt, T., Nomi, J. S., Rubinov, M., & Uddin, L. Q. (2017). [Correspondence between evoked and intrinsic functional brain network configurations](https://pmc.ncbi.nlm.nih.gov/articles/PMC6866760). *Human Brain Mapping*, 38(4), 1992-2007.

Brod, G. (2021). [Predicting as a learning strategy](https://pmc.ncbi.nlm.nih.gov/articles/PMC8642250). *Psychonomic Bulletin & Review*, 28(6), 1839-1847.

Cepeda, N. J., Pashler, H., Vul, E., Wixted, J. T., & Rohrer, D. (2006). [Distributed practice in verbal recall tasks: A review and quantitative synthesis](https://escholarship.org/uc/item/3rr6q10c). *Psychological Bulletin*, 132(3), 354-380.

Chernikova, O., Heitzmann, N., Stadler, M., Holzberger, D., Seidel, T., & Fischer, F. (2020). [Simulation-based learning in higher education: A meta-analysis](https://epub.ub.uni-muenchen.de/84298/1/0034654320933544.pdf). *Review of Educational Research*, 90(4), 499-541.

Ericsson, K. A., & Harwell, K. W. (2019). [Deliberate practice and proposed limits on the effects of practice on the acquisition of expert performance](https://pmc.ncbi.nlm.nih.gov/articles/PMC6824411). *Frontiers in Psychology*, 10, 2396.

Gobet, F., & Sala, G. (2023). [Cognitive training: A field in search of a phenomenon](https://pmc.ncbi.nlm.nih.gov/articles/PMC9903001/). *Perspectives on Psychological Science*, 18(1), 125-141.

Hervais-Adelman, A., Kumar, U., Mishra, R. K., Tripathi, V. N., Guleria, A., Singh, J. P., Eisner, F., & Huettig, F. (2019). [Learning to read recycles visual cortical networks without destruction](https://pmc.ncbi.nlm.nih.gov/articles/PMC6750915). *Science Advances*, 5(9).

Josselyn, S. A., & Tonegawa, S. (2020). [Memory engrams: Recalling the past and imagining the future](https://pmc.ncbi.nlm.nih.gov/articles/PMC7577560/). *Science*, 367(6473).

Macnamara, B. N., & Maitra, M. (2019). [The role of deliberate practice in expert performance: Revisiting Ericsson, Krampe & Tesch-Römer (1993)](https://pmc.ncbi.nlm.nih.gov/articles/PMC6731745). *Royal Society Open Science*, 6(8).

Makin, T. R., & Krakauer, J. W. (2023). [Against cortical reorganisation](https://pmc.ncbi.nlm.nih.gov/articles/PMC10662956). *eLife*, 12, e84716.

Qian, L., Burrell, M., Hennig, J. A., Matias, S., Murthy, V. N., Gershman, S. J., & Uchida, N. (2025). [Prospective contingency explains behavior and dopamine signals during associative learning](https://pubmed.ncbi.nlm.nih.gov/40102680/). *Nature Neuroscience*, 28(6), 1280-1292.

Rescorla, R. A. (1988). [Pavlovian conditioning: It’s not what you think it is](https://appstate.edu/~steelekm/classes/psy5150/Documents/Rescorla1988.pdf). *American Psychologist*, 43(3), 151-160.

Rowley, K., Miller, T., & Carlson, P. (1997). *The influence of learner control and instructional styles on student writing in a supportive environment*. Paper presented at the annual meeting of the American Educational Research Association, Chicago.

Squire, L. R., & Dede, A. J. O. (2015). [Conscious and unconscious memory systems](https://pmc.ncbi.nlm.nih.gov/articles/PMC4355270). *Cold Spring Harbor Perspectives in Biology*, 7(3), a021667.

Wenger, E., Brozzoli, C., Lindenberger, U., & Lövdén, M. (2017). [Expansion and renormalization of human brain structure during skill acquisition](https://pmc.ncbi.nlm.nih.gov/articles/PMC5697733). *Trends in Cognitive Sciences*, 21(12), 930-939.

Woollett, K., & Maguire, E. A. (2011). [Acquiring “the Knowledge” of London’s layout drives structural brain changes](https://pmc.ncbi.nlm.nih.gov/articles/PMC3268356). *Current Biology*, 21(24), 2109-2114.
