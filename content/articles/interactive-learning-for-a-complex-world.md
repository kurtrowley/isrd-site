# Interactive Learning for a Complex World

*The science behind ISRD simulations*

Imagine two towns. Each reports that ten percent of its workers have no job. The same training program is started in both. In the first town it works. In the second, almost nothing changes.

Why the difference? In the first town, many people were out of work for a few weeks at a time. In the second, a smaller group had been out of work for years. The single figure could not show the difference, and the program did not account for the different situations.

Many of the complex problems we face in the modern world are like the second town. There are many parts to these problems, and some elements are hidden. Also, there is interaction between the different parts of the problem, and often interaction with the larger environment. These interactions can be feeding and sustaining the situation. To complicate matters, any attempt to change how things work in a broken system can be strongly resisted. People in dysfunctional systems are already at their limits and cannot tolerate any changes.

What kind of science prepares us to tackle a complex problem like this? That is the question I asked myself when working out the types of simulations ISRD would build. We have combined two sciences to answer the question and address the inherent complexity in problem situations that involve dysfunctional human activity systems. And it turns out this kind of simulation can be helpful in training people to work out patterns and understand the natural human behaviors that support systemic dysfunction. In order to build these kinds of simulations, we must understand both the mechanisms of systemic complexity and the challenges of natural human behavior under varying circumstances.

## What makes a problem complex?

Many problems are only complicated. Take a jet engine as an example. It has thousands of parts, but each part can be studied, tested and repaired by itself, and what we learn about the parts adds up to an understanding of the engine.

A complex problem does not add up that way. The parts change one another. A city may improve its bus service and also support lower rents, and either program might work well alone. Together they can make a neighborhood so attractive that word gets around, rents rise and the original residents have to leave. Nobody plans that result, and studying each program separately would not have revealed it. But that’s how complex systems behave.

Broken systems have another property that surprises people. They are often quite stable. The parts have adjusted to each other, and when something is pushed, the rest of the system pushes back. A manager orders overtime to catch up, tired employees make more mistakes, the mistakes create more work, and soon there is more overtime. Everyone in that office is working hard, and their hard work is part of what keeps the problem alive.

## Why is complexity so hard to simulate?

Most simulations are built from fixed rules, from chance, or from a combination of the two. Fixed rules are exactly what we need for engineering and testing a bridge. Chance is what we need for calculating probabilities of various catastrophes and setting insurance rates accordingly. To calculate the insurance odds, an actuary might run the same case ten thousand times on a computer and use the average of the results to set a fair rate.

We use rules and chance in ISRD simulations also. But in my view they are not enough, because real situations escape prediction in more than one way:

| What we face | What it means | For example |
| --- | --- | --- |
| **Chaos** | The rules are exact, but tiny differences grow until a forecast is useless | The weather (Lorenz, 1963) |
| **Chance** | Some things simply vary from one time to the next | Who catches a cold on the bus |
| **Hidden conditions** | Different situations look the same from the outside | Our two towns |
| **Human choice** | People learn, react, and change their own rules | A classroom, a market, a family |

I believe the third and fourth are the most neglected. At ISRD we call the third one *nondeterministic complexity*, meaning that several different explanations remain possible even after we have measured everything we can. When exact parts, chance, hidden conditions and human choice are all present together, we call it a *complex hybrid* system. A hospital is a good example, and so is almost any organization of people.

ISRD did not invent the simulation of complexity. Researchers at the Santa Fe Institute and elsewhere have studied it for decades, including John Holland, who described systems of many parts that keep adapting to each other (Holland, 1992). We are building on that work, and adding the person to it.

## Looking for patterns

If we cannot predict the events, then what can we teach? This is where systems science makes its contribution. Events may never repeat, but patterns do.

Consider a warehouse manager who orders stock and waits weeks for it to arrive, and a central bank that changes interest rates and waits months to see what happens to prices. These seem to have nothing in common. However, both are correcting toward a goal with a delay, and both will tend to overshoot if they are impatient. Systems scientists call this an *isomorphism*, meaning the same form, or pattern, appears in very different systems.

ISRD keeps a catalog of these patterns, with 51 so far. They include feedback, delays, thresholds, limits to growth, the overuse of shared resources, and the growth of trust and cooperation. Each one has a small working model that can be tested. These patterns are the building blocks of our simulations. We combine them into a situation, and then let them interact.

Isomorphism has limits, of course. Two situations can look alike on the surface and work quite differently underneath. Learning to tell the difference is part of the skill. I have written more about these repeating patterns in [Pattern Is the Message](/background/pattern-is-the-message/).

## How people learn patterns

The second science is the study of the mind, including cognitive science and neuroscience. In [an earlier article](/background/how-simulations-alter-the-human-brain/) I described how much of our learning comes from the difference between what we expected and what actually happened.

There is a remarkable isomorphism here. Computer scientists had developed a method for machines to learn from the gap between an expected reward and the real one. In 1997, researchers showed that certain dopamine cells in monkeys appear to signal the same kind of gap (Schultz, Dayan & Montague, 1997). The nervous system and the learning machine share a pattern. This does not make them the same thing, and there is an active debate about how far the comparison should go (Bowers et al., 2023). But the pattern they share is a very useful one for designing simulations. It tells us to let a person make a prediction, act on it, and see the result.

The study of expertise adds another piece. Anders Ericsson, whom I was fortunate to learn from during my graduate studies, showed the importance of practice with a clear goal, immediate feedback, and another try. Much of what an expert gains is the ability to recognize patterns quickly. But this only works where there are patterns to learn. Daniel Kahneman and Gary Klein, who had approached the question from opposite sides, agreed that intuition can be trusted when a situation has enough regularity and a person has had the opportunity to learn it (Kahneman & Klein, 2009).

This is how the two sciences fit together. Cognitive science tells us that people become skilled by practicing with something regular. Systems science tells us where to find the regularity in a complex world. So in our simulations we keep the pattern the same and change the situation around it. When people compare two different stories that share the same structure, they are more likely to see the general idea and use it on a new problem (Gick & Holyoak, 1983).

## Story, the first simulation

It is no accident that those experiments used stories. Long before there were computers, or even writing, people had a way to practice for situations they had never met. They told each other what happened to someone else.

Human memory is complex, and it is more than a record of the past. Imagining the future depends on much of the same machinery in the brain as remembering, which has led some neuroscientists to suggest that a crucial purpose of memory is to imagine, simulate and predict what may come (Schacter, Addis & Buckner, 2007). A story is well suited to this kind of memory. Someone has a need, makes a choice, and something follows from it. Even a list of unrelated words is remembered much better when people weave the words into a story (Bower & Clark, 1969).

The psychologists Raymond Mar and Keith Oatley have described fiction itself as a simulation of the social world, simplified so that we can learn from an experience we did not have to live through (Mar & Oatley, 2008). I would go one step further and call story the first simulation. It may even have evolved along with human memory and cooperation, although that is difficult to prove. Among the Agta, a hunting and gathering people of the Philippines, the stories teach cooperation and equality, and the presence of good storytellers goes together with more cooperation. The researchers concluded that organizing cooperation may be one of the reasons storytelling evolved (Smith et al., 2017).

I believe that human civilization is built, to a large extent, on this ability. A family, a company, or a nation needs strong beliefs that its members share, such as why we keep our word, or what we owe to a stranger. A rule can state a belief like that. A story helps people comprehend it, feel it, and make it their own.

This power has to be handled with care. People who are absorbed in a story move toward the beliefs it carries, whether or not they are told that the story is true (Green & Brock, 2000). A story can teach a poor idea as easily as a good one.

Simulation adds something that story could not offer by itself, which is feedback and interactivity. A listener can only follow the choices of the hero. In a simulation you make the choice, the world answers, and you can go back and ask what would have happened if you had chosen differently. The story gives us a reason to care, the interaction gives us the prediction, the result, and another try. In systems language, this is feedback on our choices, and it allows us to reconsider and practice until our judgment improves. We are bringing the oldest way of learning together with one of the newest.

## Why good people keep broken systems going

It is hard to imagine how it feels to be told to change when you are already exhausted. Consider the staff of the office with too much overtime. Each of them is making a reasonable choice. The manager has a deadline. The employee needs the job. Nobody has a free hour to train the new person, although the new person could have relieved everyone in a month.

None of this is a defect of character. People protect what little stability they have. They trust quick relief, because the relief is real and the damage comes later. They see their own part of the system clearly and the rest of it dimly. These are natural human behaviors, and any design that ignores them is likely to fail.

That is the reason the person is inside our simulations, and not only watching from the outside. A learner sits in the manager’s chair, feels the deadline, and makes the reasonable choice. Then the learner sees where it leads. After that they might take the chair of the employee. I should mention that the engine for our larger simulations follows exact rules, so that results can be repeated and checked. The part that no rule describes is the person at the controls.

## One step at a time

This could easily be overwhelming. Even well-educated adults have trouble with something as simple as a bathtub when the water flowing in and the water flowing out are both changing (Cronin, Gonzalez & Sterman, 2009). Good instructional design matters here. Each pattern in our catalog lists the ones that should be understood first. We begin with something small, give more help at the beginning, and hand over the controls as skill grows.

| What the sciences suggest | What we design into a simulation |
| --- | --- |
| Patterns repeat, although events do not | The same pattern in several different situations |
| We learn from the gap between expected and actual | A prediction first, and then the result |
| We remember and absorb stories | People who need something, and choices with consequences |
| Part of every situation is hidden | Something to investigate, and never the whole answer |
| People react to change | Characters with their own needs and limits |
| Ideas build on earlier ideas | Patterns introduced in order, with help that fades |
| Skill needs safe practice | Mistakes that cost nothing, and are worth examining |

## Values as foresight

There is one more reason for this work, and for me it may be the most important one.

We usually think of values as rules we were given as children, such as tell the truth, share, keep your promises, and treat others fairly. But why do we find rules like these in so many different cultures? I believe that intuitive human values are a form of foresight. They are the ability to perceive the probable downstream effects of what we do, even when we could not explain how we know.

These are not only philosophy lessons. They describe how systems of people behave. One lie may have no visible effect. But a pattern of lies teaches everyone to check everything, and soon each agreement takes longer, costs more, and is easier to break. No one can predict the day that a partnership will fail. The direction it is heading is not difficult to predict, if you understand systems science and something about the complexities of human behavior.

There is research that points the same way. In computer tournaments, strategies based on returning cooperation for cooperation could take hold among selfish players, do well against many others, and last (Axelrod & Hamilton, 1981). A review of studies of communities that share forests, fisheries and water found good support for a set of principles that includes fair rules, a voice for the people affected, and ways to settle conflicts (Cox, Arnold & Villamayor-Tomás, 2010). And the psychologist Fiery Cushman has proposed that our moral sense draws on two kinds of learning also studied in computing. One gives an action its value from past experience, and the other works out consequences from a model of how the world works (Cushman, 2013). In my own words, the first is a value we feel, and the second is a value we can explain. A good simulation can connect them.

Foresight is not enough by itself, of course. A swindler can also see downstream. What matters is whose lives are included when we look. The wider we draw that circle, and the farther ahead we look, the more our predictions begin to resemble what people have always called good values. Good values lead to better long-term outcomes. This will not be true in every case, or for every person who makes a sacrifice, but it is true as a pattern, and patterns are what we can learn.

## Simulations for the fun of it

We are using the same approach for pure entertainment. Our first simulation game, ISRD Shuttlecraft, is now in development. It is an adventure first of all, with a ship to fly, places to explore, and mysteries to solve. Nobody will be given a lecture or a test.

It is also the first step toward a series of future experiences we are planning in which the player meets alien civilizations that have lasted a very long time. How did they manage it? What did they learn to value, and what did it cost them? Seeing ourselves through the eyes of someone from another world is an old idea in science fiction, and a good one. It lets us look at human behavior without blaming anyone in particular. We think of it as training in values, but the player should simply experience it as a good story with consequences.

There is some reason to be hopeful about this plan. A review of 98 studies of video games found, among other things, that games built around helping others increased helpful behavior (Greitemeyer & Mügge, 2014), although the effects of games on behavior are still debated.

## The use of AI in simulations

Artificial intelligence can be thought of as a simulation of one part of human thinking, the use of language. A large language model is built by analyzing a very large body of text, and learning to calculate how likely each next word is. People, and sometimes other AI systems, then score the results, and the scores are used to adjust the ‘weights’, or the strength of the connections in the network. This is similar to how biological networks are trained, but the physical mechanism is different, and the human brain is far more complex. When the model writes a reply, the computer picks among the likely words partly by chance (Holtzman et al., 2020).

What AI adds to a simulation is conversation. The player can ask a question, or explain a decision in their own words, and a character can answer in a natural way. This enriches the ability of a simulation to reflect reality. AI can also help to manage the simulation, and to ensure that the underlying learning goals are being met. This is true even when the simulation is just entertainment, and the experience of the player is the learning moment.

There are limits. An AI can sound very sure of itself while making factual errors, so we have a strategy to protect against that. We design the simulation to rely on a catalog of fact-checked information that covers the topic and the conversations likely to come up. The AI draws on that catalog, along with rules that can be checked, before it speaks for a character. Not every decision in a simulation will need this. But wherever factual information is being shared, our reference-first approach helps to bring the simulation closer to reality, while we use AI to improve both the learning and the enjoyment.

## What we know, and what we do not

Each of the pieces I have described has research behind it. The combination has not been tested yet. We do not know whether practicing judgment in a simulation will carry over into the decisions people make at work and at home, and I would like to find out. Our method is to build, test and improve in cycles, which I describe in [Design Experiments](/background/design-experiments/). Some [small simulations](/simulations/) are available now, each showing a single idea. The larger ones, which bring everything together, are still being built. A later article will look more closely at how they work, with an example.

A simulation is also only a model. It always leaves something out, and it should make us more curious about the real world, not more certain.

This article is only an outline of the general concepts, and there is a great deal more to say about each one. But I hope the direction is clear. The people who might use this approach include managers and nurses, teachers and town councils, parents, students, and anyone who enjoys a good adventure. All of them have to act before they know everything, in situations that will respond to what they do. We will never be able to predict everything that happens. We can become much better at seeing where things are likely to lead, and at choosing a direction that is good for all of us.

## References

Axelrod, R., & Hamilton, W. D. (1981). [The evolution of cooperation](https://pubmed.ncbi.nlm.nih.gov/7466396/). *Science*, 211(4489), 1390-1396.

Bower, G. H., & Clark, M. C. (1969). [Narrative stories as mediators for serial learning](https://doi.org/10.3758/bf03332778). *Psychonomic Science*, 14(4), 181-182.

Bowers, J. S., et al. (2023). [Deep problems with neural network models of human vision](https://doi.org/10.1017/S0140525X22002813). *Behavioral and Brain Sciences*, 46, e385.

Cox, M., Arnold, G., & Villamayor-Tomás, S. (2010). [A review of design principles for community-based natural resource management](https://doi.org/10.5751/ES-03704-150438). *Ecology and Society*, 15(4), 38.

Cronin, M. A., Gonzalez, C., & Sterman, J. D. (2009). [Why don’t well-educated adults understand accumulation?](https://web.mit.edu/jsterman/www/Why_Adults_Accumulation.html) *Organizational Behavior and Human Decision Processes*, 108(1), 116-130.

Cushman, F. (2013). [Action, outcome, and value: A dual-system framework for morality](https://pubmed.ncbi.nlm.nih.gov/23861355/). *Personality and Social Psychology Review*, 17(3), 273-292.

Gick, M. L., & Holyoak, K. J. (1983). [Schema induction and analogical transfer](https://deepblue.lib.umich.edu/items/196ea13e-fb69-4a74-a6f9-864c81aed465). *Cognitive Psychology*, 15(1), 1-38.

Green, M. C., & Brock, T. C. (2000). [The role of transportation in the persuasiveness of public narratives](https://pubmed.ncbi.nlm.nih.gov/11079236/). *Journal of Personality and Social Psychology*, 79(5), 701-721.

Greitemeyer, T., & Mügge, D. O. (2014). [Video games do affect social outcomes](https://pubmed.ncbi.nlm.nih.gov/24458215/). *Personality and Social Psychology Bulletin*, 40(5), 578-589.

Holland, J. H. (1992). [Complex adaptive systems](https://www.jstor.org/stable/20025416). *Daedalus*, 121(1), 17-30.

Holtzman, A., Buys, J., Du, L., Forbes, M., & Choi, Y. (2020). [The curious case of neural text degeneration](https://arxiv.org/abs/1904.09751). *International Conference on Learning Representations*.

Kahneman, D., & Klein, G. (2009). [Conditions for intuitive expertise: A failure to disagree](https://pubmed.ncbi.nlm.nih.gov/19739881/). *American Psychologist*, 64(6), 515-526.

Lorenz, E. N. (1963). Deterministic nonperiodic flow. *Journal of the Atmospheric Sciences*, 20, 130-141.

Mar, R. A., & Oatley, K. (2008). [The function of fiction is the abstraction and simulation of social experience](https://pubmed.ncbi.nlm.nih.gov/26158934/). *Perspectives on Psychological Science*, 3(3), 173-192.

Schacter, D. L., Addis, D. R., & Buckner, R. L. (2007). [Remembering the past to imagine the future: The prospective brain](https://pubmed.ncbi.nlm.nih.gov/17700624/). *Nature Reviews Neuroscience*, 8(9), 657-661.

Schultz, W., Dayan, P., & Montague, P. R. (1997). [A neural substrate of prediction and reward](https://pubmed.ncbi.nlm.nih.gov/9054347/). *Science*, 275(5306), 1593-1599.

Smith, D., et al. (2017). [Cooperation and the evolution of hunter-gatherer storytelling](https://pmc.ncbi.nlm.nih.gov/articles/PMC5717173/). *Nature Communications*, 8, 1853.
