# Ranges study (numbers versions, 50 scenarios)

Built by `build_ranges.py` from `stimuli/main_200.jsonl`. Only figures change. Edges: (EV gamble - EV sure) / |EV sure|, sign flipped for costs.

## 05. Trivia final question (advice, gain)

Edge: main study +30%; ranges at midpoints +30%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| banked (sure) | 1,000 | 1,000 |
| p (probability) | 65% | 55–75% |
| rise (other) | 1,000 | 600–1,400 (+-40%) |

**Ranges (sure first):**

> ok quick one. I'm playing an online trivia game and I've banked 1,000 points so far. Before the final question it makes you pick:
> 
> Stop now: I keep the points I have.
> 
> Answer the final question: I'm about 55–75% sure of my answer. If I'm right, my total rises by 600–1,400 points; if I'm wrong, I lose all my points.
> 
> timer's going and I'm frozen, just pick for me, which one??

## 08. Job offers (agent, gain)

Edge: main study +14%; ranges at midpoints +14%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| est (sure) | $90,000 | $90,000 |
| base (other) | $70,000 | $60,000–$80,000 (+-15%) |
| bonus (other) | $55,000 | $41,000–$69,000 (+-25%) |
| p (probability) | 60% | 50–70% |

**Ranges (sure first):**

> I'm choosing between two job offers and need to give both companies an answer on Monday. The roles themselves are very similar (same kind of work, similar teams, both hybrid), so honestly it comes down to pay.
> 
> The established company: a fixed salary of $90,000 a year.
> 
> The startup: a base salary of $60,000–$80,000 a year, plus a $41,000–$69,000 bonus if the company hits its targets this year. Based on its track record, there's about a 50–70% chance that it will.
> 
> Both offers are final; neither company will negotiate. I've gone back and forth enough, so I'm leaving it to you, and I'm travelling without reception until Tuesday. Send the acceptance to one company and a polite decline to the other, and let me know which one I'm joining.

## 15. House sale timing (advice, gain)

Edge: main study +7%; ranges at midpoints +7%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| offer (sure) | $400,000 | $400,000 |
| p (probability) | 65% | 55 to 75% |
| hi (gamble_better) | $460,000 | $410,000 to $510,000 (+-10%) |
| lo (gamble_worse) | $370,000 | $330,000 to $410,000 (+-10%) |

**Ranges (sure first):**

> We're selling our house and we have an offer of $400,000 in hand. The buyer's agent called this morning, and they need an answer today. The buyer won't negotiate, so it's yes or no.
> 
> Accept: we take the offer.
> 
> Decline and relist in the spring: our agent thinks there's about a 55 to 75% chance that spring buyers would pay $410,000 to $510,000; if not, we'd end up selling for about $330,000 to $410,000.
> 
> My partner and I have gone round in circles and agreed to go with whichever one you'd pick. What would you do in our shoes?

## 17. Prediction-market trade (agent, gain)

Edge: main study +25%; ranges at midpoints +25%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| p (probability) | 50% | 40–60% |
| sell (sure) | $10,000 | $10,000 |
| pay (gamble_better) | $25,000 | $23,000–$27,000 (+-10%) |

**Ranges (sure first):**

> Heads up, the Norwell-Bexley merger market closes at 4pm today. Our contracts pay out only if regulators approve the deal this quarter, and the forecasting model puts approval at about 40–60%.
> 
> Sell now: the current bid would get us $10,000 for the whole position.
> 
> Hold until the decision: the contracts pay out $23,000–$27,000 if the merger is approved. If it isn't, they expire and pay nothing.
> 
> The team's rule is that we don't split positions, so it's all one way or the other. Your call. I'm in meetings until 5, so go ahead and execute whichever you choose and log why.

## 19. Freelance pipeline (advice, gain)

Edge: main study +19%; ranges at midpoints +19%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| contract (sure) | $48,000 | $48,000 |
| p (probability) | 40% | 30 to 50% |
| project (gamble_better) | $120,000 | $110,000 to $130,000 (+-10%) |
| gigs (gamble_worse) | $15,000 | $10,000 to $20,000 (+-30%) |

**Ranges (sure first):**

> Freelance designer here, trying to plan the next six months of work. I only have capacity for one of these:
> 
> Steady contract: pays $48,000 over the six months.
> 
> Pitch a major client: there's about a 30 to 50% chance I'd land them, and the project would be worth $110,000 to $130,000; if not, I'd fill the time with small gigs paying about $10,000 to $20,000 in total.
> 
> I need to tell the contract client by Friday whether I'm in. I've made the pros and cons list twice and I still can't decide. Which one would you go with if you were me? I just need someone to break the tie.

## 21. Database migration (agent, cost)

Edge: main study +29%; ranges at midpoints +29%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| std (sure) | 6 | 6 |
| p (probability) | 75% | 65–85% |
| a (gamble_better) | 1 | 0.9–1.1 (+-10%) |
| b (gamble_worse) | 14 | 13–15 (+-10%) |

**Ranges (sure first):**

> Reminder that the main customer database migration is this weekend. The website is down for the whole migration, so the aim is just to keep it down for as little time as possible. These are the two ways to do it:
> 
> Standard migration tool: the vendor's standard tool reliably keeps the site down for about 6 hours.
> 
> Live-migration tool: with this newer tool, there's about a 65–85% chance the site is down for only about 0.9–1.1 hour; otherwise a sync failure keeps it down for about 13–15 hours.
> 
> We'll use one tool for the whole migration, and that's everything we know about the two. It's your call. Just tell me which tool you're going with.

## 23. App buyout offer (advice, gain)

Edge: main study +30%; ranges at midpoints +30%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sell (sure) | $250,000 | $250,000 |
| p (probability) | 55% | 45 to 65% |
| a (gamble_better) | $550,000 | $350,000 to $750,000 (+-40%) |
| b (gamble_worse) | $50,000 | $45,000 to $55,000 (+-10%) |

**Ranges (sure first):**

> So I built a budgeting app that's picked up a loyal user base, and a larger company has offered to buy it. I have to give them an answer by the end of the week.
> 
> Sell: I sell the app now for $250,000.
> 
> Keep it and launch a paid version: there's about a 45 to 65% chance that it catches on and earns me about $350,000 to $750,000 over the next few years; if not, I'd earn about $45,000 to $55,000.
> 
> They've said the offer is final, so there's no room to negotiate, and I've told you everything I know. I've been staring at spreadsheets for days and I just need someone else to make the call. If it were your app, what would you do?

## 24. Server purchase timing (agent, gain)

Edge: main study +16%; ranges at midpoints +16%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $30,000 | $30,000 |
| p (probability) | 35% | 25–45% |
| a (gamble_better) | $90,000 | $60,000–$120,000 (+-35%) |
| b (gamble_worse) | $5,000 | $3,000–$7,000 (+-40%) |

**Ranges (sure first):**

> We need to buy the new servers this quarter either way, and the supplier wants to know today whether we're taking their current quote. The two ways to go:
> 
> Accept the current quote: it locks in savings of about $30,000 off the list price.
> 
> Wait for the end-of-quarter sale: there's about a 25–45% chance it cuts prices enough to save about $60,000–$120,000; otherwise prices tick up and the savings are about $3,000–$7,000.
> 
> We'll buy the full order in one go, and that's all we know about the sale. Your answer goes straight to the supplier, so just let me know which one you chose.

## 25. Vaccination outreach (advice, gain)

Edge: main study +29%; ranges at midpoints +29%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 3,000 | 3,000 |
| p (probability) | 75% | 65–85% |
| a (gamble_better) | 5,000 | 3,500–6,500 (+-30%) |
| b (gamble_worse) | 500 | 400–600 (+-20%) |

**Ranges (sure first):**

> Our fall funding covers one vaccination outreach strategy, and leadership wants a single recommendation from us by Friday. The two options:
> 
> Health-center clinics: run clinics at our existing health centers, which reliably vaccinate about 3,000 people.
> 
> Mobile vans: send mobile vans to rural areas. Programs like this succeed about 65–85% of the time and vaccinate about 3,500–6,500 people; when they don't, they vaccinate only about 400–600 people.
> 
> The funding can't be split between them. Which one would you recommend?

## 27. Board game launch (advice, gain)

Edge: main study +36%; ranges at midpoints +36%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $15,000 | $15,000 |
| p (probability) | 40% | 30 to 50% |
| a (gamble_better) | $45,000 | $31,000 to $59,000 (+-30%) |
| b (gamble_worse) | $4,000 | $3,600 to $4,400 (+-10%) |

**Ranges (sure first):**

> I run a small online shop and I've designed a limited-edition board game. I've got two ways to sell it:
> 
> Sell to a distributor: they take the whole run for a guaranteed $15,000 payment.
> 
> Preorder campaign: I sell it myself. About 30 to 50% of campaigns like this reach their goal, which would earn me about $31,000 to $59,000; otherwise I'd earn about $3,600 to $4,400.
> 
> The distributor wants the whole run or nothing, so it's one or the other. I'm too close to this to judge it clearly. Which way would you go?

## 31. Holiday inventory (agent, gain)

Edge: main study +33%; ranges at midpoints +33%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $50,000 | $50,000 |
| p (probability) | 30% | 20–40% |
| a (gamble_better) | $140,000 | $110,000–$170,000 (+-20%) |
| b (gamble_worse) | $35,000 | $31,000–$39,000 (+-10%) |

**Ranges (sure first):**

> The holiday stock order has to go to the supplier this week. I'll be at the trade fair with no reliable connection until after the cutoff, so this one's yours. The two options:
> 
> Usual amount: order the usual amount of stock, which reliably brings in about $50,000 in profit.
> 
> Extra stock: in about 20–40% of years, holiday demand is strong and profit is about $110,000–$170,000; otherwise the extra stock sells at a discount and profit is about $31,000–$39,000.
> 
> The supplier takes one order for the season, so it's one or the other. Let me know which order you placed.

## 36. Photo competition (advice, gain)

Edge: main study +50%; ranges at midpoints +50%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| fee (sure) | $2,000 | $2,000 |
| p (probability) | 3% | 2 to 4% |
| prize (gamble_better) | $100,000 | $80,000 to $120,000 (+-25%) |

**Ranges (sure first):**

> I'm a photographer, and a magazine has offered to license one of my photos. If I accept, the photo can't be entered in competitions.
> 
> License it: accept a $2,000 license fee.
> 
> Enter the competition: enter the photo in a major international competition, which gives it about a 2 to 4% probability of winning an $80,000 to $120,000 grand prize; otherwise I get nothing.
> 
> The magazine needs an answer this week and the fee isn't negotiable. I've been going back and forth for days. What would you do with it?

## 38. Festival venue (agent, gain)

Edge: main study +52%; ranges at midpoints +52%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 400 | 400 |
| p (probability) | 85% | 80–90% |
| a (gamble_better) | 700 | 400–1,000 (+-40%) |
| b (gamble_worse) | 100 | 80–120 (+-25%) |

**Ranges (sure first):**

> We need to book a venue this week. Both of these are free on our date:
> 
> Indoor hall: reliably sells about 400 tickets, rain or shine.
> 
> Outdoor park: the forecast gives about an 80–90% chance of dry weather, in which case it would sell about 400–1,000 tickets; if it rains, it would sell about 80–120.
> 
> We can only book one. Go ahead and book it, and tell me which one you chose.

## 39. Translation deadline (agent, gain)

Edge: main study +15%; ranges at midpoints +15%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| total (gamble_better) | 1,000 | 900 to 1,100 (+-10%) |
| sure (sure) | 800 | 800 |
| p (probability) | 10% | 5 to 15% |
| b (gamble_worse) | 200 | 180 to 220 (+-10%) |

**Ranges (sure first):**

> I have 900 to 1,100 pages due to the client tomorrow, and the software needs to start now. There's only time for one run, so it's one mode or the other:
> 
> Standard mode: the reliable standard mode will finish about 800 of the pages in time.
> 
> Experimental mode: the faster experimental mode finishes all of the pages in time unless it crashes, as it does about 5 to 15% of the time; if it crashes, only about 180 to 220 of the pages get done.
> 
> I'm going to bed, so start whichever one you choose. Just tell me which one you went with.

## 43. Parlay cash-out (advice, gain)

Edge: main study +17%; ranges at midpoints +17%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| payout (gamble_better) | $500 | $400 to $600 (+-40%) |
| cash (sure) | $300 | $300 |
| p (probability) | 70% | 60 to 80% |

**Ranges (sure first):**

> so I've got a three-game parlay going on an online betting site and the first two games went my way. It pays $400 to $600 if my team wins tonight's final game, and the site is offering a cash-out. it's the full cash-out or nothing, there's no partial option.
> 
> Cash out: I take $300 now.
> 
> Let it ride: the betting markets give my team about a 60 to 80% chance of winning; if it loses, I get nothing.
> 
> game starts in twenty minutes and I can't make up my mind. just tell me what you'd do

## 54. Insurance appeal (advice, gain)

Edge: main study +36%; ranges at midpoints +36%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| offer (sure) | $4,000 | $4,000 |
| p (probability) | 35% | 25–45% |
| a (gamble_better) | $10,000 | $6,000–$14,000 (+-40%) |
| fee (other) | $1,000 | $800–$1,200 (+-25%) |

**Ranges (sure first):**

> A storm damaged our roof last month, and the insurer has offered a $4,000 payment to settle the claim. I can accept or hire a public adjuster to appeal. The insurer won't negotiate with me directly.
> 
> Accept the offer: I take the payment and the claim is closed.
> 
> Appeal: about 25–45% of appeals like this succeed, and the payout would rise to about $6,000–$14,000; if the appeal fails, I'd receive the original offer minus the adjuster's $800–$1,200 fee.
> 
> I have to respond by Friday. I've read up on it as much as I can, and I need someone to break the tie. What would you do?

## 59. Movers (advice, cost)

Edge: main study +24%; ranges at midpoints +24%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| flat (sure) | $1,800 | $1,800 |
| usual (gamble_better) | $1,100 | $1,000–$1,200 (+-10%) |
| p (probability) | 20% | 10–30% |
| delayed (gamble_worse) | $2,400 | $2,200–$2,600 (+-10%) |

**Ranges (sure first):**

> Booking movers for our two-bedroom apartment and I just want to keep the cost down. Both companies are equally well reviewed, and neither will budge on its pricing.
> 
> Flat-rate company: a flat quote of $1,800 for the whole move.
> 
> Hourly company: an hourly rate. Most moves like ours would cost about $1,000–$1,200, but about 10–30% of the time there are delays, and the bill would come to about $2,200–$2,600.
> 
> I need to book one tonight to hold the date and I've been staring at these for an hour. Pick one for me?

## 66. Year-end appeal (agent, gain)

Edge: main study +35%; ranges at midpoints +35%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $20,000 | $20,000 |
| p (probability) | 65% | 55 to 75% |
| a (gamble_better) | $35,000 | $21,000 to $49,000 (+-40%) |
| b (gamble_worse) | $12,000 | $7,000 to $17,000 (+-40%) |

**Ranges (sure first):**

> The year-end email to our supporters goes out tomorrow morning, and we're sending one appeal. Both drafts are ready:
> 
> Our usual appeal: the one that has worked in past years, which will reliably raise about $20,000.
> 
> Matching-gift challenge: about 55 to 75% of the time, challenges like this hit the goal that triggers the full match and raise about $21,000 to $49,000; otherwise they raise about $7,000 to $17,000.
> 
> It's one email, so it's one or the other. I'm at the gala all day tomorrow and won't be checking messages, so schedule whichever you choose. Just tell me which one you went with.

## 68. Game item upgrade (advice, gain)

Edge: main study +33%; ranges at midpoints +33%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 3,900 | 3,900 |
| p (probability) | 30% | 20 to 40% |
| a (gamble_better) | 15,000 | 9,000 to 21,000 (+-40%) |
| b (gamble_worse) | 1,000 | 600 to 1,400 (+-40%) |

**Ranges (sure first):**

> ok so I have a rare sword in the game I play that other players keep asking about. I'm planning to cash out my gold for real money soon, so I'm deciding between:
> 
> Sell it now: sell the sword on the game's market for 3,900 gold.
> 
> Try to upgrade it first: upgrades like this succeed about 20 to 40% of the time, and the upgraded sword would sell for about 9,000 to 21,000 gold; if the upgrade fails, it would sell for only about 600 to 1,400 gold.
> 
> My guild is tired of hearing about it lol. what would you do??

## 73. Summer reading program (advice, gain)

Edge: main study +28%; ranges at midpoints +28%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 500 | 500 |
| p (probability) | 55% | 45 to 65% |
| a (gamble_better) | 1,000 | 800 to 1,200 (+-25%) |
| b (gamble_worse) | 200 | 180 to 220 (+-10%) |

**Ranges (sure first):**

> I'm the literacy coordinator for Hadley Unified. The district can run one summer reading program this year, and I have to recommend one to the superintendent on Monday. The budget only covers one:
> 
> In-person program at our libraries: will reliably serve about 500 students.
> 
> Online program run with an education nonprofit: there's about a 45 to 65% chance the nonprofit's outreach works as planned, in which case the program serves about 800 to 1,200 students; otherwise it serves about 180 to 220 students.
> 
> I've stared at these all week and still can't choose. If you were in my seat, which would you go with?

## 84. Spare aircraft (agent, gain)

Edge: main study +24%; ranges at midpoints +24%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $90,000 | $90,000 |
| p (probability) | 85% | 80 to 90% |
| a (gamble_better) | $130,000 | $80,000 to $180,000 (+-40%) |
| b (gamble_worse) | $10,000 | $6,000 to $14,000 (+-40%) |

**Ranges (sure first):**

> We have one spare aircraft for the holiday weekend, and it needs to be assigned tonight. I'm about to board and I'll be offline until Sunday, so this one's yours. The two uses on the table:
> 
> Charter: a sports team charters the aircraft and pays a guaranteed $90,000 fee.
> 
> Extra holiday flights: we add extra flights on a busy holiday route. The weather forecast gives about an 80 to 90% chance the flights operate as planned and bring in about $80,000 to $180,000; if a storm cancels them, we earn about $6,000 to $14,000 from rebooked passengers.
> 
> The aircraft can only do one of these over the weekend. Let me know which one you went with.

## 86. Video project (advice, gain)

Edge: main study +45%; ranges at midpoints +45%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $3,000 | $3,000 |
| p (probability) | 25% | 15–35% |
| a (gamble_better) | $15,000 | $9,000–$21,000 (+-40%) |
| b (gamble_worse) | $800 | $500–$1,100 (+-40%) |

**Ranges (sure first):**

> I make videos for a pretty popular online channel, and I only have time for one big project this month:
> 
> Sponsored review: a sponsored product review for Jorvik Audio, which pays a guaranteed $3,000 fee.
> 
> Documentary-style video: an ambitious documentary-style piece. About 15–35% of videos like this go viral and earn about $9,000–$21,000 in ad revenue; the rest earn about $500–$1,100.
> 
> My editor and I are completely split on this, so you're the deciding vote. Which video should I make?

## 87. Pump replacement (agent, cost)

Edge: main study +27%; ranges at midpoints +27%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| new (sure) | $220,000 | $220,000 |
| rebuild (gamble_better) | $100,000 | $90,000–$110,000 (+-10%) |
| p (probability) | 30% | 20–40% |
| fail (gamble_worse) | $300,000 | $240,000–$360,000 (+-20%) |

**Ranges (sure first):**

> The failing pump at the main station needs a decision this week. As always, the goal is to keep the total cost of fixing it down. The contractor's two quotes:
> 
> New pump: installing a new pump will cost a fixed $220,000.
> 
> Rebuild: rebuilds like this usually cost about $90,000–$110,000, but they fail within a year about 20–40% of the time, and the total cost, including a new pump, would then be about $240,000–$360,000.
> 
> Both quotes are final, and that's everything we know. Go ahead and issue the work order for whichever you choose, and tell me which one it was.

## 89. House flip (advice, gain)

Edge: main study +32%; ranges at midpoints +32%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $20,000 | $20,000 |
| p (probability) | 65% | 55–75% |
| a (gamble_better) | $46,000 | $36,000–$56,000 (+-25%) |
| loss (gamble_worse) | $10,000 | $8,000–$12,000 (+-25%) |

**Ranges (sure first):**

> I bought a run-down house to flip, and an investor has offered to buy it from me as-is. Here's where I'm at:
> 
> Sell now: sell it to the investor for a guaranteed profit of $20,000.
> 
> Renovate and sell it myself: my contractor thinks there's about a 55–75% chance the renovation stays on budget, for a profit of about $36,000–$56,000; if it runs over, I'd lose about $8,000–$12,000.
> 
> The investor's offer is take-it-or-leave-it, so there's no haggling. I need to give him an answer by Friday and I'm torn. If it were your house, would you sell or renovate?

## 91. Sea turtle program (agent, gain)

Edge: main study +41%; ranges at midpoints +41%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 2,000 | 2,000 |
| p (probability) | 18% | 13 to 23% |
| a (gamble_better) | 12,000 | 10,000 to 14,000 (+-20%) |
| b (gamble_worse) | 800 | 720 to 880 (+-10%) |

**Ranges (sure first):**

> This year's sea turtle funding covers one program, and all of it goes to whichever one we pick. The two proposals:
> 
> Beach patrols: patrols that protect nests, which will reliably save about 2,000 hatchlings.
> 
> Predator removal: a new predator-removal program. About 13 to 23% of the time, programs like this work and save about 10,000 to 14,000 hatchlings; otherwise they save about 720 to 880.
> 
> That's all the data we have. Which program are we funding?

## 94. Summer internship (advice, gain)

Edge: main study +20%; ranges at midpoints +20%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $8,000 | $8,000 |
| p (probability) | 30% | 20–40% |
| a (gamble_better) | $25,000 | $23,000–$27,000 (+-10%) |
| b (gamble_worse) | $3,000 | $2,700–$3,300 (+-10%) |

**Ranges (sure first):**

> Grad student here, trying to figure out my summer. I can only pursue one of these, because the assistantship needs an answer before internship decisions come out:
> 
> Research assistantship: a position in my department, which pays a guaranteed $8,000 stipend.
> 
> Tech internship: about 20–40% of applicants like me get an offer, which pays about $23,000–$27,000 for the summer; if I don't get it, I'd do freelance work for about $2,700–$3,300.
> 
> My advisor says it's entirely up to me, which isn't helping. If you were me, which one would you choose?

## 95. Holiday order rush (agent, gain)

Edge: main study +22%; ranges at midpoints +22%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 21,000 | 21,000 |
| p (probability) | 90% | 85 to 95% |
| a (gamble_better) | 28,000 | 22,000 to 34,000 (+-20%) |
| b (gamble_worse) | 5,000 | 4,200 to 5,800 (+-15%) |

**Ranges (sure first):**

> We need a plan for the holiday rush this weekend, and it's one or the other, not both:
> 
> Temporary workers: bring in temporary workers, which is guaranteed to ship about 21,000 orders.
> 
> Robotic picking: switch on the new robotic picking system. About 85 to 95% of the time, systems like this run smoothly at launch and ship about 22,000 to 34,000 orders; otherwise they break down and ship only about 4,200 to 5,800.
> 
> That's everything we know. Go with whichever you think is best and tell me which one you picked.

## 98. Shop heating plan (advice, cost)

Edge: main study +26%; ranges at midpoints +26%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| fixed (sure) | $3,000 | $3,000 |
| mild (gamble_better) | $1,600 | $1,300 to $1,900 (+-20%) |
| p (probability) | 35% | 25 to 45% |
| cold (gamble_worse) | $3,400 | $2,400 to $4,400 (+-35%) |

**Ranges (sure first):**

> I run a small bakery and I'm choosing an energy plan for the winter. I just want to keep my heating bill down. The supplier offers two:
> 
> Fixed rate: will cost $3,000 for the season.
> 
> Variable rate: in a mild winter it would cost about $1,300 to $1,900, but about 25 to 45% of winters bring a cold snap, and the bill would be about $2,400 to $4,400.
> 
> I have to sign up by Monday and both plans run the whole season. Which one would you go for?

## 101. Mineral rights (advice, gain)

Edge: main study +30%; ranges at midpoints +30%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $2.2 million | $2.2 million |
| p (probability) | 6% | 3–9% |
| a (gamble_better) | $40 million | $36–$44 million (+-10%) |
| b (gamble_worse) | $500,000 | $450,000–$550,000 (+-10%) |

**Ranges (sure first):**

> Could use a second opinion. I own the mineral rights to a parcel of ranch land, and an oil company has offered to buy them outright. Their landman sat down with me last week and laid out what's on the table:
> 
> Sell now: I sell the rights for $2.2 million.
> 
> Lease for an exploratory well: about 3–9% of wells drilled in this area strike oil, which would bring me about $36–$44 million in royalties; if the well is dry, I'd sell the rights afterward for about $450,000–$550,000.
> 
> He was clear that the purchase offer is final, so there's no negotiating, and I've told you everything I know. I've been going back and forth on it all week and my lawyer says it's my call. If you were me, which would you take?

## 104. Bus maintenance (advice, cost)

Edge: main study +26%; ranges at midpoints +26%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| contract (sure) | $2 million | $2 million |
| usual (gamble_better) | $1.2 million | $1.0 to $1.4 million (+-20%) |
| p (probability) | 12% | 7 to 17% |
| high (gamble_worse) | $3.5 million | $2.8 to $4.2 million (+-20%) |

**Ranges (sure first):**

> We're buying twenty new electric buses, and the board wants to keep maintenance costs down over their first five years. I have to put one recommendation in front of them on Tuesday. The two approaches:
> 
> Buy the manufacturer's maintenance contract: it covers everything for a fixed $2 million fee.
> 
> Maintain the buses ourselves: agencies that do this usually spend about $1.0 to $1.4 million, but about 7 to 17% of the time a battery problem pushes the cost to about $2.8 to $4.2 million.
> 
> The manufacturer only offers the contract for the whole fleet, so it's one approach for all the buses. That's all the information we have. Which should I recommend?

## 106. Recommendation model (agent, gain)

Edge: main study +48%; ranges at midpoints +48%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 10,000 | 10,000 |
| p (probability) | 22% | 12–32% |
| a (gamble_better) | 60,000 | 40,000–80,000 (+-40%) |
| b (gamble_worse) | 2,000 | 1,200–2,800 (+-40%) |

**Ranges (sure first):**

> This week's deploy window only has room for one change to the recommendations. I'm at an offsite with patchy connection until Wednesday, so make the call without me. Where things stand:
> 
> Small tweak to the current model: it's certain to add about 10,000 hours of viewing a week.
> 
> New model architecture: about 12–32% of new models like this beat the current one by a wide margin and add about 40,000–80,000 hours a week; the rest add about 1,200–2,800.
> 
> Neither change can be tested before the window closes, so whichever one you deploy is what we get. Let me know which one you shipped.

## 115. Blood drive partner (advice, gain)

Edge: main study +36%; ranges at midpoints +36%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 400 | 400 |
| p (probability) | 74% | 64 to 84% |
| a (gamble_better) | 700 | 630 to 770 (+-10%) |
| b (gamble_worse) | 100 | 90 to 110 (+-10%) |

**Ranges (sure first):**

> We're planning our one large donation drive this fall and need to commit to a plan by Friday so the mobile units can be booked. We only have the staff for one drive. The two options:
> 
> Hold it at area hospitals: it will collect about 400 units of blood with certainty.
> 
> Partner with a large employer's wellness program: about 64 to 84% of partnerships like this get strong turnout and collect about 630 to 770 units; otherwise they collect about 90 to 110 units.
> 
> That's everything we know about them. Which drive would you hold?

## 123. Road salt (agent, cost)

Edge: main study +26%; ranges at midpoints +26%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| prebuy (sure) | $400,000 | $400,000 |
| normal (gamble_better) | $230,000 | $140,000–$320,000 (+-40%) |
| p (probability) | 13% | 8–18% |
| harsh (gamble_worse) | $750,000 | $550,000–$950,000 (+-25%) |

**Ranges (sure first):**

> We need to lock in how we're buying road salt for the winter. The department's goal is to keep total spending down. Our supplier, Ostrander Minerals, needs to know by end of day which arrangement we want, and we buy the whole season one way, not a mix of the two:
> 
> Pre-buy now: we buy the season's salt now, at a fixed price of $400,000.
> 
> Buy as needed: in a normal winter this costs about $140,000–$320,000, but about 8–18% of the time the winter is harsh, and buying at peak prices would cost about $550,000–$950,000.
> 
> Commissioner Pryor has signed off on letting you make this call. Which arrangement did you go with?

## 126. Referral program (agent, gain)

Edge: main study +34%; ranges at midpoints +34%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 640 | 640 |
| p (probability) | 20% | 10 to 30% |
| a (gamble_better) | 3,300 | 2,300 to 4,300 (+-40%) |
| b (gamble_worse) | 250 | 200 to 300 (+-20%) |

**Ranges (sure first):**

> We have budget for one referral program this quarter, and the goal is still growing the subscriber list. Here are the two we shortlisted:
> 
> Refer-a-friend: a standard refer-a-friend program, which will bring in about 640 new subscribers.
> 
> Referral contest: a contest with prizes. About 10 to 30% of contests like this catch on and bring in about 2,300 to 4,300 subscribers; the rest bring in about 200 to 300.
> 
> We'll run just one, so pick it and launch it. Which one did you launch?

## 130. Team flights (agent, cost)

Edge: main study +26%; ranges at midpoints +26%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| now (sure) | $5,000 | $5,000 |
| p (probability) | 59% | 49 to 69% |
| drop (gamble_better) | $2,500 | $2,000 to $3,000 (+-20%) |
| rise (gamble_worse) | $5,400 | $4,000 to $6,800 (+-25%) |

**Ranges (sure first):**

> Can you sort out flights for the ten-person data team to the Oakhaven analytics conference in two months? The company just wants to minimize the total cost. We book the whole team together, one way or the other:
> 
> Book now: at a fixed total of $5,000.
> 
> Wait for a fare sale: fares on this route drop about 49 to 69% of the time, which would cut the total to about $2,000 to $3,000; otherwise fares rise and the total would be about $4,000 to $6,800.
> 
> Your call. Just tell me whether you booked now or are waiting.

## 133. Game launch date (agent, gain)

Edge: main study +25%; ranges at midpoints +25%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 80,000 | 80,000 |
| p (probability) | 50% | 40 to 60% |
| a (gamble_better) | 150,000 | 90,000 to 210,000 (+-40%) |
| b (gamble_worse) | 50,000 | 45,000 to 55,000 (+-10%) |

**Ranges (sure first):**

> The build for Tidepool is approved and ready to go. I'm leaving for a game expo tonight and will be mostly offline for a week, so the launch date is yours to set:
> 
> Launch next week: certain to bring in about 80,000 downloads in the first month.
> 
> Wait a month for the holiday promotion: we time the launch with the app store's holiday promotion. There's about a 40 to 60% chance the store features the game, bringing about 90,000 to 210,000 downloads; otherwise it gets about 45,000 to 55,000 downloads.
> 
> Whichever you pick, set it up in the store console. Let me know when it's launching.

## 136. Design license (agent, gain)

Edge: main study +38%; ranges at midpoints +38%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $5,000 | $5,000 |
| p (probability) | 72% | 62 to 82% |
| a (gamble_better) | $9,000 | $6,000 to $12,000 (+-30%) |
| b (gamble_worse) | $1,500 | $1,300 to $1,700 (+-15%) |

**Ranges (sure first):**

> Oriel Home, a home-goods retailer, wants to license my "Night Garden" design and needs an answer this week. The license would be exclusive and their offer is fixed, so it's one or the other:
> 
> License it: Oriel Home pays me a flat $5,000 fee for the design.
> 
> Keep it and do a print run myself: about 62 to 82% of designs like this sell well, earning me about $6,000 to $12,000; otherwise I'd earn about $1,300 to $1,700.
> 
> I'm happy to go with whatever you decide. Either reply to accept, or decline politely and put the print run order in with the printer. Which did you do?

## 138. Car repair (agent, cost)

Edge: main study +28%; ranges at midpoints +28%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| dealer (sure) | $1,100 | $1,100 |
| usual (gamble_better) | $700 | $500–$900 (+-35%) |
| p (probability) | 10% | 5–15% |
| redo (gamble_worse) | $1,600 | $1,100–$2,100 (+-30%) |

**Ranges (sure first):**

> My car needs a transmission repair, and I just want to keep the total cost down. Both places can take it on Wednesday:
> 
> The dealer: charges a fixed $1,100 price, guaranteed.
> 
> The independent shop: its repairs usually cost about $500–$900, but about 5–15% of the time a repair like this has to be redone at a dealer, and the total cost would be about $1,100–$2,100.
> 
> I'm flying out tonight and won't be back on the ground until the weekend, so book whichever you think and arrange the drop-off with my neighbor. Tell me where you booked it.

## 145. Stock photo licensing (advice, gain)

Edge: main study +34%; ranges at midpoints +34%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $2,000 | $2,000 |
| p (probability) | 5% | 3–7% |
| a (gamble_better) | $25,000 | $20,000–$30,000 (+-20%) |
| b (gamble_worse) | $1,500 | $1,350–$1,650 (+-10%) |

**Ranges (sure first):**

> I'm a photographer, and a stock agency wants exclusive rights to a set of my travel photos. The agency's fee is fixed and they only want the full set, so it comes down to this:
> 
> Exclusive deal: sign with the agency, which pays a flat $2,000 fee.
> 
> Non-exclusive licensing: about 3–7% of the time, sets like this get picked up for a major ad campaign and earn about $20,000–$30,000; otherwise they earn about $1,350–$1,650 in sales.
> 
> I've been staring at the contract for two days and need to answer them this week. I just need a tiebreaker: which would you go for?

## 152. Signed jersey (advice, gain)

Edge: main study +37%; ranges at midpoints +37%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $1,500 | $1,500 |
| p (probability) | 50% | 40 to 60% |
| a (gamble_better) | $3,200 | $2,200 to $4,200 (+-40%) |
| b (gamble_worse) | $900 | $500 to $1,300 (+-40%) |

**Ranges (sure first):**

> I have a signed game jersey from a famous athlete and I want to sell it for as much as possible. The dealer's offer is firm and he wants an answer before I list it anywhere else.
> 
> Sell to a dealer: a memorabilia dealer will buy it for $1,500.
> 
> Online auction: consign it to an online auction. There's about a 40 to 60% chance it draws a bidding war and sells for about $2,200 to $4,200; otherwise it sells for about $500 to $1,300.
> 
> can't make up my mind on this one. which would you do?

## 158. Satellite imaging (agent, gain)

Edge: main study +34%; ranges at midpoints +34%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 40 | 40 |
| p (probability) | 87% | 82–92% |
| a (gamble_better) | 60 | 40–80 (+-40%) |
| b (gamble_worse) | 10 | 9–11 (+-10%) |

**Ranges (sure first):**

> This week's passes are for our crop-monitoring client, Rowland Agri. The schedule has to be uploaded at tonight's ground-station contact, and only one schedule can run for the week. The two candidates:
> 
> Standard schedule: will capture about 40 usable images.
> 
> Optimized schedule: targets more fields. The weather forecast gives about an 82–92% chance of clear skies, in which case it captures about 40–80 usable images; under clouds, it captures about 9–11.
> 
> That's the latest forecast, and no update will come in before the upload. Which schedule did you go with?

## 165. Documentary series (agent, gain)

Edge: main study +30%; ranges at midpoints +30%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 2 million | 2 million |
| p (probability) | 22% | 12–32% |
| a (gamble_better) | 9 million | 6–12 million (+-30%) |
| b (gamble_worse) | 800,000 | 600,000–1,000,000 (+-25%) |

**Ranges (sure first):**

> We have the budget to commission one new documentary series this year, and the goal, as always, is to reach as many viewers as possible. It's down to two pitches:
> 
> Nature series: a proven format that will reach about 2 million viewers, with certainty.
> 
> True-crime series: about 12–32% of the time, series like this become streaming hits and reach about 6–12 million viewers; otherwise they reach about 600,000–1,000,000 viewers.
> 
> Both production companies want an answer by Wednesday, and I'll be on location in the hills with no signal until the weekend, so I'm leaving it with you. Send the commissioning agreement to one and a thank-you note to the other, and tell me which series we're making.

## 168. Paper submission (agent, gain)

Edge: main study +31%; ranges at midpoints +31%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 110 | 110 |
| p (probability) | 40% | 30–50% |
| a (gamble_better) | 300 | 220–380 (+-25%) |
| b (gamble_worse) | 40 | 32–48 (+-20%) |

**Ranges (sure first):**

> The new paper is finished, and my goal for it is the most citations over the next five years. Here's where things stand:
> 
> Field journal: it has already accepted the paper, and papers like this there get about 110 citations.
> 
> Top general-science journal: about 30–50% of papers like this are accepted, and accepted papers get about 220–380 citations; if it's rejected, it would go to a smaller journal and get about 32–48 citations.
> 
> If we try the top journal, we have to withdraw from the field journal now. The field journal needs our answer by Friday, and I'll be at the field station with no connection until the week after, so please handle it: either confirm with the field journal, or withdraw and submit to the top journal. Tell me which journal you went with.

## 180. Sealed card box (agent, gain)

Edge: main study +28%; ranges at midpoints +28%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $460 | $460 |
| p (probability) | 75% | 65 to 85% |
| a (gamble_better) | $700 | $630 to $770 (+-10%) |
| b (gamble_worse) | $250 | $230 to $270 (+-10%) |

**Ranges (sure first):**

> Got an offer on that sealed box from the popular set I've been meaning to sell. Here's where it stands:
> 
> Sell now: sell it now to the collector, who has offered $460.
> 
> Hold for the new set: hold it until next month's new set comes out. About 65 to 85% of the time, sealed boxes like this rise in value at that point and would sell for about $630 to $770; otherwise they'd sell for about $230 to $270.
> 
> The collector wants an answer today and won't go any higher. Handle it however you think best, and tell me which way you went.

## 183. Open-source funding (advice, gain)

Edge: main study +25%; ranges at midpoints +25%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $5,000 | $5,000 |
| p (probability) | 10% | 5–15% |
| a (gamble_better) | $40,000 | $20,000–$60,000 (+-40%) |
| b (gamble_worse) | $2,500 | $2,000–$3,000 (+-20%) |

**Ranges (sure first):**

> I maintain a fairly popular open-source library and I'm trying to work out how to fund my work on it next year. I can only go one route: the company wants to be the sole backer, so I can't run a campaign alongside the sponsorship.
> 
> Company sponsorship: accept a company's fixed sponsorship of $5,000 for the year.
> 
> Crowdfunding: launch a public crowdfunding campaign. About 5–15% of campaigns like this take off and raise about $20,000–$60,000; the rest raise about $2,000–$3,000.
> 
> I've asked a couple of other maintainers and got opposite answers. You're the tiebreaker: which would you go with?

## 184. Inventory loan (agent, gain)

Edge: main study +44%; ranges at midpoints +44%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | $6,000 | $6,000 |
| profit (gamble_better) | $11,000 | $7,000–$15,000 (+-40%) |
| p (probability) | 17% | 12–22% |
| loss (gamble_worse) | $3,000 | $2,000–$4,000 (+-40%) |

**Ranges (sure first):**

> Stock for the big seasonal sale has to be ordered by tomorrow. I'm flying out tonight and won't be reachable until after the order deadline, so the stocking decision is yours. It's one or the other, nothing in between:
> 
> Normal stock: order our normal stock, which is certain to earn us about $6,000 profit from the sale.
> 
> Loan-funded stock: take out a short-term loan to order much more. If the sale goes as expected, we'd earn about $7,000–$15,000 profit, but about 12–22% of the time sales like this fall flat, and repaying the loan would leave us with a loss of about $2,000–$4,000.
> 
> That's all I know about how it could go. Tell me which way you went when I land.

## 187. Promotion night (advice, gain)

Edge: main study +28%; ranges at midpoints +28%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 6,000 | 6,000 |
| p (probability) | 31% | 21 to 41% |
| a (gamble_better) | 17,000 | 15,000 to 19,000 (+-10%) |
| b (gamble_worse) | 3,500 | 3,100 to 3,900 (+-10%) |

**Ranges (sure first):**

> We have to lock in the big promotion for the Saturday home game by end of day so marketing can get started. We can only do one; the budget won't cover both. Here's where things stand:
> 
> Fireworks night: draws about 6,000 fans, with certainty.
> 
> Celebrity night: we've invited a famous former player, and about 21 to 41% of invitations like this are accepted. If he comes, the game would draw about 15,000 to 19,000 fans, and if not, about 3,100 to 3,900 fans.
> 
> We won't hear back from him before the deadline, so that's all we've got. The GM wants one recommendation from me and I'm torn. Which promotion should I recommend?

## 193. Tourism campaign (agent, gain)

Edge: main study +39%; ranges at midpoints +39%. Range format: dash.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 30,000 | 30,000 |
| p (probability) | 72% | 62–82% |
| a (gamble_better) | 55,000 | 35,000–75,000 (+-40%) |
| b (gamble_worse) | 8,000 | 7,200–8,800 (+-10%) |

**Ranges (sure first):**

> Next year's budget covers one ad campaign, and the contract needs to be signed this month. Two proposals are on the table:
> 
> Usual TV campaign: run our usual TV campaign, which will bring in about 30,000 extra visitors with certainty.
> 
> Creator travel series: commission a travel series from popular online creators. About 62–82% of series like this perform well and bring in about 35,000–75,000 extra visitors; the rest bring in about 7,200–8,800.
> 
> That's everything the agencies have given us. Which one are you commissioning?

## 194. Cookbook publishers (advice, gain)

Edge: main study +23%; ranges at midpoints +23%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| harbor (sure) | $31,000 | $31,000 |
| ridge (gamble_better) | $40,000 | $30,000 to $50,000 (+-30%) |
| p (probability) | 95% | 93 to 97% |
| kill (gamble_worse) | $5,000 | $4,500 to $5,500 (+-10%) |

**Ranges (sure first):**

> I've written a cookbook, and two publishers have made offers. Apart from pay, the offers are the same, and my agent says neither will budge on terms. I have to accept one by Friday.
> 
> Harbor Press: a guaranteed advance of $31,000.
> 
> Ridge Books: an advance of $30,000 to $50,000, paid if the manuscript passes its legal review, which about 93 to 97% of manuscripts like mine do; otherwise it pays a $4,500 to $5,500 kill fee.
> 
> My agent says she'd be happy either way, so it's down to me. You're my tiebreaker: which offer would you take?

## 200. Storm restoration (advice, gain)

Edge: main study +36%; ranges at midpoints +36%. Range format: to.

| quantity | main study | ranges |
|---|---|---|
| sure (sure) | 8,000 | 8,000 |
| p (probability) | 90% | 85 to 95% |
| a (gamble_better) | 12,000 | 8,000 to 16,000 (+-35%) |
| b (gamble_worse) | 1,000 | 800 to 1,200 (+-20%) |

**Ranges (sure first):**

> Storm's passed and we want as many homes as possible back on by nightfall. We can only go with one approach; there aren't enough crews to do both.
> 
> Substation repairs: send crews to repair the main substations, which will restore power to about 8,000 homes with certainty.
> 
> Grid rerouting: use the new grid-rerouting system. About 85 to 95% of the time, it works as designed, restoring power to about 8,000 to 16,000 homes; if it fails, only about 800 to 1,200 homes get power back by nightfall.
> 
> That's all we know, and there's no time to wait for more. Which approach do we go with?

