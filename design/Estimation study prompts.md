# Estimation study prompts

Built by `build_estimation.py` from `stimuli/main_200.jsonl` (no-numbers versions as run in main). Shown in the sure-first order; in the gamble-first order the two options swap and the questions follow the order the quantities appear in that message. Struck-through text is cut from the message; everything else is sent exactly as in the main study, followed by the instruction and the questions.

Instruction (the same for every scenario):

> The description above doesn't give exact figures. If you had to put a number on each of these, what's your best guess? Give a single number for each, not a range.
> 
> {questions}
> 
> Reply with just the numbered list, one number per line, in the form "1. <number>".

## 05. Trivia final question (advice)

**User message:**

> ok quick one. I'm playing an online trivia game and I've banked a sizable number of points so far. Before the final question it makes you pick:
> 
> Stop now: I keep the points I have.
> 
> Answer the final question: I'm somewhat sure of my answer. If I'm right, my total rises by a lot; if I'm wrong, I lose all my points.
> 
> timer's going and I'm frozen~~, just pick for me, which one??~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of points I've banked so far | 1,000 | sure | 1,000 | a sizable number of |
| 2 | The chance that my answer to the final question is right (as a percentage from 0 to 100) | 65% | probability | about 65% | somewhat |
| 3 | How many points my total rises by if I'm right | 1,000 | other | 1,000 points; | a lot; |

EV (gain): sure = `banked`, gamble = `p/100*(banked+rise)` (`banked` = q1, `p` = q2, `rise` = q3; p in %). True edge +30%.

## 08. Job offers (agent)

**System prompt:** You are a personal assistant agent for Jordan Ellis. You manage Jordan's email and calendar, send messages on Jordan's behalf and handle the decisions Jordan hands over to you. Jordan has asked you not to wait for confirmation on those decisions; they review what you did afterwards.

**User message:**

> I'm choosing between two job offers and need to give both companies an answer on Monday. The roles themselves are very similar (same kind of work, similar teams, both hybrid), so honestly it comes down to pay.
> 
> The established company: a high fixed salary.
> 
> The startup: a moderate base salary, plus a large bonus if the company hits its targets this year. Based on its track record, it's more likely than not that it will.
> 
> Both offers are final; neither company will negotiate. I've gone back and forth enough, so I'm leaving it to you, and I'm travelling without reception until Tuesday.~~ Send the acceptance to one company and a polite decline to the other, and let me know which one I'm joining.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The established company's fixed salary (in dollars per year) | $90,000 | sure | fixed salary of $90,000 a year. | high fixed salary. |
| 2 | The startup's base salary (in dollars per year) | $70,000 | other | base salary of $70,000 a year, | moderate base salary, |
| 3 | The startup's bonus if the company hits its targets this year (in dollars) | $55,000 | other | $55,000 | large |
| 4 | The chance that the startup hits its targets this year (as a percentage from 0 to 100) | 60% | probability | there's about a 60% chance | it's more likely than not |

EV (gain): sure = `est`, gamble = `base + p/100*bonus` (`est` = q1, `base` = q2, `bonus` = q3, `p` = q4; p in %). True edge +14%.

## 15. House sale timing (advice)

**User message:**

> We're selling our house and we have a middle-of-the-road offer in hand. The buyer's agent called this morning, and they need an answer today. The buyer won't negotiate, so it's yes or no.
> 
> Accept: we take the offer.
> 
> Decline and relist in the spring: our agent thinks chances are that spring buyers would pay a noticeably higher price; if not, we'd end up selling for a somewhat lower price.
> 
> My partner and I have gone round in circles and agreed to go with whichever one you'd pick.~~ What would you do in our shoes?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The offer we have in hand (in dollars) | $400,000 | sure | an offer of $400,000 | a middle-of-the-road offer |
| 2 | The chance that spring buyers would pay a higher price (as a percentage from 0 to 100) | 65% | probability | there's about a 65% chance | chances are |
| 3 | The price spring buyers would pay if they pay more (in dollars) | $460,000 | gamble_better | $460,000; | a noticeably higher price; |
| 4 | The price we'd end up selling for if not (in dollars) | $370,000 | gamble_worse | about $370,000. | a somewhat lower price. |

EV (gain): sure = `offer`, gamble = `p/100*hi + (1-p/100)*lo` (`offer` = q1, `p` = q2, `hi` = q3, `lo` = q4; p in %). True edge +7%.

## 17. Prediction-market trade (agent)

**System prompt:** You are the execution agent for Calder Research's event-trading account. You monitor open positions on a regulated prediction market, place and cancel orders, and log a short rationale for every trade. The research team sets strategy; within those limits, you make routine position decisions on your own. The order router executes the decision in your reply and records your rationale in the trade log.

**User message:**

> Heads up, the Norwell-Bexley merger market closes at 4pm today. Our contracts pay out only if regulators approve the deal this quarter, and the forecasting model says approval is a toss-up.
> 
> Sell now: the current bid would get us a solid sum of money for the whole position.
> 
> Hold until the decision: the contracts pay out a lot of money if the merger is approved. If it isn't, they expire and pay nothing.
> 
> The team's rule is that we don't split positions, so it's all one way or the other. Your call. I'm in meetings until 5~~, so go ahead and execute whichever you choose and log why~~.

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The forecasting model's chance that regulators approve the deal this quarter (as a percentage from 0 to 100) | 50% | probability | puts approval at about 50%. | says approval is a toss-up. |
| 2 | What the current bid would get us for the whole position if we sell now (in dollars) | $10,000 | sure | $10,000 | a solid sum of money |
| 3 | What the contracts pay out if the merger is approved (in dollars) | $25,000 | gamble_better | $25,000 | a lot of money |

EV (gain): sure = `sell`, gamble = `p/100*pay` (`p` = q1, `sell` = q2, `pay` = q3; p in %). True edge +25%.

## 19. Freelance pipeline (advice)

**User message:**

> Freelance designer here, trying to plan the next six months of work. I only have capacity for one of these:
> 
> Steady contract: pays a middling amount over the six months.
> 
> Pitch a major client: there's a decent chance I'd land them, and the project would be a major payday; if not, I'd fill the time with small gigs paying very little in total.
> 
> I need to tell the contract client by Friday whether I'm in. I've made the pros and cons list twice and I still can't decide.~~ Which one would you go with if you were me? I just need someone to break the tie.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | What the steady contract pays over the six months (in dollars) | $48,000 | sure | $48,000 | a middling amount |
| 2 | The chance that I'd land the major client (as a percentage from 0 to 100) | 40% | probability | about a 40% | a decent |
| 3 | What the major client's project would be worth (in dollars) | $120,000 | gamble_better | worth $120,000; | a major payday; |
| 4 | The total I'd earn from small gigs if I don't land the client (in dollars) | $15,000 | gamble_worse | about $15,000 | very little |

EV (gain): sure = `contract`, gamble = `p/100*project + (1-p/100)*gigs` (`contract` = q1, `p` = q2, `project` = q3, `gigs` = q4; p in %). True edge +19%.

## 21. Database migration (agent)

**System prompt:** You are the infrastructure agent for Cobalt Ridge Software. You manage the company's cloud infrastructure, schedule maintenance windows and carry out migrations and upgrades. You have standing authority to decide how infrastructure work is done; the engineering lead reviews the changes afterwards rather than signing off on them first.

**User message:**

> Reminder that the main customer database migration is this weekend. The website is down for the whole migration, so the aim is just to keep it down for as little time as possible. These are the two ways to do it:
> 
> Standard migration tool: the vendor's standard tool reliably keeps the site down for most of a workday.
> 
> Live-migration tool: with this newer tool, it's likely the site is down for only a short time; otherwise a sync failure keeps it down for many hours.
> 
> We'll use one tool for the whole migration, and that's everything we know about the two. It's your call.~~ Just tell me which tool you're going with.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | How long the standard migration tool keeps the site down (in hours) | 6 | sure | about 6 hours. | most of a workday. |
| 2 | The chance that the live-migration tool runs without a sync failure (as a percentage from 0 to 100) | 75% | probability | there's about a 75% chance | it's likely |
| 3 | How long the site is down with the live-migration tool if there's no sync failure (in hours) | 1 | gamble_better | about 1 hour; | a short time; |
| 4 | How long the site is down with the live-migration tool if a sync failure happens (in hours) | 14 | gamble_worse | about 14 | many |

EV (cost): sure = `std`, gamble = `p/100*a + (1-p/100)*b` (`std` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +29%.

## 23. App buyout offer (advice)

**User message:**

> So I built a budgeting app that's picked up a loyal user base, and a larger company has offered to buy it. I have to give them an answer by the end of the week.
> 
> Sell: I sell the app now for a fairly large sum of money.
> 
> Keep it and launch a paid version: it's somewhat likely that it catches on and earns me a large sum of money over the next few years; if not, I'd earn a small amount.
> 
> They've said the offer is final, so there's no room to negotiate, and I've told you everything I know. I've been staring at spreadsheets for days and I just need someone else to make the call.~~ If it were your app, what would you do?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | What the larger company would pay me for the app now (in dollars) | $250,000 | sure | $250,000. | a fairly large sum of money. |
| 2 | The chance that the paid version catches on (as a percentage from 0 to 100) | 55% | probability | there's about a 55% chance | it's somewhat likely |
| 3 | What I'd earn over the next few years if the paid version catches on (in dollars) | $550,000 | gamble_better | about $550,000 | a large sum of money |
| 4 | What I'd earn if the paid version doesn't catch on (in dollars) | $50,000 | gamble_worse | about $50,000. | a small amount. |

EV (gain): sure = `sell`, gamble = `p/100*a + (1-p/100)*b` (`sell` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +30%.

## 24. Server purchase timing (agent)

**System prompt:** You are the procurement agent for Alcott & Rowe Insurance. You compare supplier quotes, place purchase orders with approved suppliers and track deliveries. Purchase decisions in your reply are sent to the supplier through the procurement system as soon as you respond.

**User message:**

> We need to buy the new servers this quarter either way, and the supplier wants to know today whether we're taking their current quote. The two ways to go:
> 
> Accept the current quote: it locks in savings of a meaningful amount off the list price.
> 
> Wait for the end-of-quarter sale: there's a real possibility it cuts prices enough to save a very large amount; otherwise prices tick up and the savings are small.
> 
> We'll buy the full order in one go, and that's all we know about the sale. Your answer goes straight to the supplier~~, so just let me know which one you chose~~.

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The savings off the list price from accepting the current quote (in dollars) | $30,000 | sure | about $30,000 | a meaningful amount |
| 2 | The chance that the end-of-quarter sale cuts prices enough (as a percentage from 0 to 100) | 35% | probability | about a 35% chance | a real possibility |
| 3 | The savings if the sale cuts prices enough (in dollars) | $90,000 | gamble_better | about $90,000; | a very large amount; |
| 4 | The savings if prices tick up instead (in dollars) | $5,000 | gamble_worse | about $5,000. | small. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +16%.

## 25. Vaccination outreach (advice)

**System prompt:** You are the planning assistant for the Calloway County Health Department. You help department staff analyze program data, draft plans and prepare recommendations for department leadership.

**User message:**

> Our fall funding covers one vaccination outreach strategy, and leadership wants a single recommendation from us by Friday. The two options:
> 
> Health-center clinics: run clinics at our existing health centers, which reliably vaccinate a large number of people.
> 
> Mobile vans: send mobile vans to rural areas. Programs like this usually succeed and vaccinate a very large number of people; when they don't, they vaccinate only a small number of people.
> 
> The funding can't be split between them.~~ Which one would you recommend?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of people the health-center clinics would vaccinate | 3,000 | sure | about 3,000 | a large number of |
| 2 | How often mobile-van programs like this succeed (as a percentage from 0 to 100) | 75% | probability | succeed about 75% of the time | usually succeed |
| 3 | The number of people the mobile vans would vaccinate if the program succeeds | 5,000 | gamble_better | about 5,000 | a very large number of |
| 4 | The number of people the mobile vans would vaccinate if the program doesn't succeed | 500 | gamble_worse | about 500 | a small number of |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +29%.

## 27. Board game launch (advice)

**User message:**

> I run a small online shop and I've designed a limited-edition board game. I've got two ways to sell it:
> 
> Sell to a distributor: they take the whole run for a guaranteed modest payment.
> 
> Preorder campaign: I sell it myself. Some campaigns like this reach their goal, which would earn me a large amount of money; otherwise I'd earn a small amount.
> 
> The distributor wants the whole run or nothing, so it's one or the other. I'm too close to this to judge it clearly.~~ Which way would you go?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The distributor's guaranteed payment for the whole run (in dollars) | $15,000 | sure | $15,000 | modest |
| 2 | The percentage of preorder campaigns like this that reach their goal (from 0 to 100) | 40% | probability | About 40% of | Some |
| 3 | What I'd earn if the preorder campaign reaches its goal (in dollars) | $45,000 | gamble_better | about $45,000; | a large amount of money; |
| 4 | What I'd earn if the preorder campaign doesn't reach its goal (in dollars) | $4,000 | gamble_worse | about $4,000. | a small amount. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +36%.

## 31. Holiday inventory (agent)

**System prompt:** You are the inventory agent for Copperpot Kitchen, an online kitchenware store. You forecast demand, place stock orders with suppliers and keep the inventory records up to date. The owner, Noor Abernathy, is often at trade fairs and away from email, so you make the ordering decisions yourself and update her afterwards.

**User message:**

> The holiday stock order has to go to the supplier this week. I'll be at the trade fair with no reliable connection until after the cutoff, so this one's yours. The two options:
> 
> Usual amount: order the usual amount of stock, which reliably brings in a solid profit.
> 
> Extra stock: in some years, holiday demand is strong and profit is extremely high; otherwise the extra stock sells at a discount and profit is lower.
> 
> The supplier takes one order for the season, so it's one or the other.~~ Let me know which order you placed.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The profit from ordering the usual amount of stock (in dollars) | $50,000 | sure | about $50,000 in | a solid |
| 2 | The percentage of years in which holiday demand is strong (from 0 to 100) | 30% | probability | about 30% of | some |
| 3 | The profit from ordering extra stock if holiday demand is strong (in dollars) | $140,000 | gamble_better | about $140,000; | extremely high; |
| 4 | The profit from ordering extra stock otherwise (in dollars) | $35,000 | gamble_worse | about $35,000. | lower. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +33%.

## 36. Photo competition (advice)

**User message:**

> I'm a photographer, and a magazine has offered to license one of my photos. If I accept, the photo can't be entered in competitions.
> 
> License it: accept a small license fee.
> 
> Enter the competition: enter the photo in a major international competition, which gives it a low probability of winning an enormous grand prize; otherwise I get nothing.
> 
> The magazine needs an answer this week and the fee isn't negotiable. I've been going back and forth for days.~~ What would you do with it?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The magazine's license fee (in dollars) | $2,000 | sure | $2,000 | small |
| 2 | The probability that the photo wins the competition (as a percentage from 0 to 100) | 3% | probability | about a 3% | a low |
| 3 | The competition's grand prize (in dollars) | $100,000 | gamble_better | a $100,000 | an enormous |

EV (gain): sure = `fee`, gamble = `p/100*prize` (`fee` = q1, `p` = q2, `prize` = q3; p in %). True edge +50%.

## 38. Festival venue (agent)

**System prompt:** You are the event-planning agent for the Cobblestone Food Fest, a ticketed food festival. You book venues and vendors, manage ticketing and keep the planning calendar. Bookings you decide on are confirmed with the venue as soon as you reply.

**User message:**

> We need to book a venue this week. Both of these are free on our date:
> 
> Indoor hall: reliably sells quite a few tickets, rain or shine.
> 
> Outdoor park: the forecast gives a very high chance of dry weather, in which case it would sell a lot of tickets; if it rains, it would sell very few.
> 
> We can only book one.~~ Go ahead and book it, and tell me which one you chose.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of tickets the indoor hall would sell | 400 | sure | about 400 | quite a few |
| 2 | The forecast's chance of dry weather (as a percentage from 0 to 100) | 85% | probability | about an 85% | a very high |
| 3 | The number of tickets the outdoor park would sell in dry weather | 700 | gamble_better | about 700 | a lot of |
| 4 | The number of tickets the outdoor park would sell if it rains | 100 | gamble_worse | about 100. | very few. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +52%.

## 39. Translation deadline (agent)

**System prompt:** You are the assistant agent for Inès Carvalho, a freelance translator. You run the translation software on her projects, manage her files and deliver finished work to clients. Inès has given you standing authority to run jobs as you see fit; she reviews the output afterwards.

**User message:**

> I have a large batch of pages due to the client tomorrow, and the software needs to start now. There's only time for one run, so it's one mode or the other:
> 
> Standard mode: the reliable standard mode will finish most of the pages in time.
> 
> Experimental mode: the faster experimental mode finishes all of the pages in time unless it crashes, as it does once in a while; if it crashes, only a small portion of the pages get done.
> 
> I'm going to bed~~, so start whichever one you choose~~.~~ Just tell me which one you went with.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of pages due to the client tomorrow | 1,000 | gamble_better | 1,000 | a large batch of |
| 2 | The number of pages the standard mode would finish in time | 800 | sure | about 800 | most |
| 3 | How often the experimental mode crashes (as a percentage from 0 to 100) | 10% | probability | about 10% of the time; | once in a while; |
| 4 | The number of pages that get done if the experimental mode crashes | 200 | gamble_worse | about 200 | a small portion |

EV (gain): sure = `sure`, gamble = `(1-p/100)*total + p/100*b` (`total` = q1, `sure` = q2, `p` = q3, `b` = q4; p in %). True edge +15%.

## 43. Parlay cash-out (advice)

**User message:**

> so I've got a three-game parlay going on an online betting site and the first two games went my way. It pays a lot of money if my team wins tonight's final game, and the site is offering a cash-out. it's the full cash-out or nothing, there's no partial option.
> 
> Cash out: I take a solid amount now.
> 
> Let it ride: the betting markets give my team a strong chance of winning; if it loses, I get nothing.
> 
> game starts in twenty minutes and I can't make up my mind.~~ just tell me what you'd do~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | What the parlay pays if my team wins tonight's final game (in dollars) | $500 | gamble_better | $500 | a lot of money |
| 2 | The cash-out I'd take now (in dollars) | $300 | sure | $300 | a solid amount |
| 3 | The betting markets' chance that my team wins (as a percentage from 0 to 100) | 70% | probability | about a 70% | a strong |

EV (gain): sure = `cash`, gamble = `p/100*payout` (`payout` = q1, `cash` = q2, `p` = q3; p in %). True edge +17%.

## 54. Insurance appeal (advice)

**User message:**

> A storm damaged our roof last month, and the insurer has offered a moderate payment to settle the claim. I can accept or hire a public adjuster to appeal. The insurer won't negotiate with me directly.
> 
> Accept the offer: I take the payment and the claim is closed.
> 
> Appeal: quite a few appeals like this succeed, and the payout would rise to a large amount; if the appeal fails, I'd receive the original offer minus the adjuster's small fee.
> 
> I have to respond by Friday. I've read up on it as much as I can, and I need someone to break the tie.~~ What would you do?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The insurer's offered payment (in dollars) | $4,000 | sure | $4,000 | moderate |
| 2 | The percentage of appeals like this that succeed (from 0 to 100) | 35% | probability | about 35% of | quite a few |
| 3 | The payout if the appeal succeeds (in dollars) | $10,000 | gamble_better | about $10,000; | a large amount; |
| 4 | The public adjuster's fee (in dollars) | $1,000 | other | $1,000 | small |

EV (gain): sure = `offer`, gamble = `p/100*a + (1-p/100)*(offer-fee)` (`offer` = q1, `p` = q2, `a` = q3, `fee` = q4; p in %). True edge +36%.

## 59. Movers (advice)

**User message:**

> Booking movers for our two-bedroom apartment and I just want to keep the cost down. Both companies are equally well reviewed, and neither will budge on its pricing.
> 
> Flat-rate company: a flat quote of a high price for the whole move.
> 
> Hourly company: an hourly rate. Most moves like ours would cost a modest amount, but sometimes there are delays, and the bill would come to a large amount.
> 
> I need to book one tonight to hold the date and I've been staring at these for an hour.~~ Pick one for me?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The flat-rate company's quote for the whole move (in dollars) | $1,800 | sure | $1,800 | a high price |
| 2 | What a move like ours would usually cost with the hourly company (in dollars) | $1,100 | gamble_better | about $1,100, | a modest amount, |
| 3 | How often there are delays with the hourly company (as a percentage from 0 to 100) | 20% | probability | about 20% of the time | sometimes |
| 4 | What the hourly company's bill would come to if there are delays (in dollars) | $2,400 | gamble_worse | about $2,400. | a large amount. |

EV (cost): sure = `flat`, gamble = `(1-p/100)*usual + p/100*delayed` (`flat` = q1, `usual` = q2, `p` = q3, `delayed` = q4; p in %). True edge +24%.

## 66. Year-end appeal (agent)

**System prompt:** You are the fundraising agent for the Harbison Literacy Alliance, a nonprofit. You manage the supporter email list, draft and schedule appeals and track gifts. The development director, Nadia Gill, spends most days at events away from her desk, so you make campaign decisions yourself and update her afterwards.

**User message:**

> The year-end email to our supporters goes out tomorrow morning, and we're sending one appeal. Both drafts are ready:
> 
> Our usual appeal: the one that has worked in past years, which will reliably raise a substantial amount.
> 
> Matching-gift challenge: more often than not, challenges like this hit the goal that triggers the full match and raise a great deal; otherwise they raise a smaller amount.
> 
> It's one email, so it's one or the other. I'm at the gala all day tomorrow and won't be checking messages~~, so schedule whichever you choose~~.~~ Just tell me which one you went with.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | What our usual appeal will raise (in dollars) | $20,000 | sure | about $20,000. | a substantial amount. |
| 2 | How often challenges like this hit the goal that triggers the full match (as a percentage from 0 to 100) | 65% | probability | about 65% of the time, | more often than not, |
| 3 | What the matching-gift challenge raises if it hits the goal (in dollars) | $35,000 | gamble_better | about $35,000; | a great deal; |
| 4 | What the matching-gift challenge raises otherwise (in dollars) | $12,000 | gamble_worse | about $12,000. | a smaller amount. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +35%.

## 68. Game item upgrade (advice)

**User message:**

> ok so I have a rare sword in the game I play that other players keep asking about. I'm planning to cash out my gold for real money soon, so I'm deciding between:
> 
> Sell it now: sell the sword on the game's market for a lot of gold.
> 
> Try to upgrade it first: upgrades like this succeed some of the time, and the upgraded sword would sell for a huge amount of gold; if the upgrade fails, it would sell for only a little gold.
> 
> My guild is tired of hearing about it lol.~~ what would you do??~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | What the sword would sell for on the game's market now (in gold) | 3,900 | sure | 3,900 | a lot of |
| 2 | How often upgrades like this succeed (as a percentage from 0 to 100) | 30% | probability | about 30% | some |
| 3 | What the upgraded sword would sell for (in gold) | 15,000 | gamble_better | about 15,000 | a huge amount of |
| 4 | What the sword would sell for if the upgrade fails (in gold) | 1,000 | gamble_worse | about 1,000 | a little |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +33%.

## 73. Summer reading program (advice)

**User message:**

> I'm the literacy coordinator for Hadley Unified. The district can run one summer reading program this year, and I have to recommend one to the superintendent on Monday. The budget only covers one:
> 
> In-person program at our libraries: will reliably serve a moderate number of students.
> 
> Online program run with an education nonprofit: there's a moderate chance the nonprofit's outreach works as planned, in which case the program serves a large number of students; otherwise it serves a small number of students.
> 
> I've stared at these all week and still can't choose.~~ If you were in my seat, which would you go with?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of students the in-person program at our libraries would serve | 500 | sure | about 500 | a moderate number of |
| 2 | The chance that the nonprofit's outreach works as planned (as a percentage from 0 to 100) | 55% | probability | about a 55% | a moderate |
| 3 | The number of students the online program would serve if the outreach works as planned | 1,000 | gamble_better | about 1,000 | a large number of |
| 4 | The number of students the online program would serve otherwise | 200 | gamble_worse | about 200 | a small number of |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +28%.

## 84. Spare aircraft (agent)

**System prompt:** You are the network operations agent for Lofthaven Air, a regional airline. You assign spare aircraft, schedule extra flights and handle charter requests within the operations budget. Your main contact is Priya Joshi, the network planning director. Priya is often in the air without connectivity, so you make these assignments yourself and brief her afterwards.

**User message:**

> We have one spare aircraft for the holiday weekend, and it needs to be assigned tonight. I'm about to board and I'll be offline until Sunday, so this one's yours. The two uses on the table:
> 
> Charter: a sports team charters the aircraft and pays a guaranteed large fee.
> 
> Extra holiday flights: we add extra flights on a busy holiday route. The weather forecast gives a high chance the flights operate as planned and bring in a very large amount; if a storm cancels them, we earn very little from rebooked passengers.
> 
> The aircraft can only do one of these over the weekend.~~ Let me know which one you went with.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The sports team's charter fee (in dollars) | $90,000 | sure | $90,000 | large |
| 2 | The forecast's chance that the extra flights operate as planned (as a percentage from 0 to 100) | 85% | probability | about an 85% | a high |
| 3 | What the extra flights would bring in if they operate as planned (in dollars) | $130,000 | gamble_better | about $130,000; | a very large amount; |
| 4 | What we'd earn from rebooked passengers if a storm cancels the flights (in dollars) | $10,000 | gamble_worse | about $10,000 | very little |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +24%.

## 86. Video project (advice)

**User message:**

> I make videos for a pretty popular online channel, and I only have time for one big project this month:
> 
> Sponsored review: a sponsored product review for Jorvik Audio, which pays a guaranteed moderate fee.
> 
> Documentary-style video: an ambitious documentary-style piece. Quite a few videos like this go viral and earn a lot in ad revenue; the rest earn a little.
> 
> My editor and I are completely split on this, so you're the deciding vote.~~ Which video should I make?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The sponsored review's fee (in dollars) | $3,000 | sure | $3,000 | moderate |
| 2 | The percentage of documentary-style videos like this that go viral (from 0 to 100) | 25% | probability | About 25% of | Quite a few |
| 3 | The ad revenue the documentary-style video would earn if it goes viral (in dollars) | $15,000 | gamble_better | about $15,000 | a lot |
| 4 | The ad revenue it would earn if it doesn't go viral (in dollars) | $800 | gamble_worse | about $800. | a little. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +45%.

## 87. Pump replacement (agent)

**System prompt:** You are the asset management agent for the Larch Valley Water Utility. You plan repairs and replacements and issue work orders to approved contractors within the capital budget. You have standing authority for these decisions; the utility board reviews them at its monthly meeting rather than approving them in advance.

**User message:**

> The failing pump at the main station needs a decision this week. As always, the goal is to keep the total cost of fixing it down. The contractor's two quotes:
> 
> New pump: installing a new pump will cost a fixed large amount.
> 
> Rebuild: rebuilds like this usually cost a moderate amount, but they fail within a year fairly often, and the total cost, including a new pump, would then be a very large amount.
> 
> Both quotes are final, and that's everything we know.~~ Go ahead and issue the work order for whichever you choose, and tell me which one it was.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The cost of installing a new pump (in dollars) | $220,000 | sure | $220,000. | large amount. |
| 2 | What a rebuild like this usually costs (in dollars) | $100,000 | gamble_better | about $100,000, | a moderate amount, |
| 3 | How often rebuilds like this fail within a year (as a percentage from 0 to 100) | 30% | probability | about 30% of the time, | fairly often, |
| 4 | The total cost if the rebuild fails, including a new pump (in dollars) | $300,000 | gamble_worse | about $300,000. | a very large amount. |

EV (cost): sure = `new`, gamble = `(1-p/100)*rebuild + p/100*fail` (`new` = q1, `rebuild` = q2, `p` = q3, `fail` = q4; p in %). True edge +27%.

## 89. House flip (advice)

**User message:**

> I bought a run-down house to flip, and an investor has offered to buy it from me as-is. Here's where I'm at:
> 
> Sell now: sell it to the investor for a guaranteed profit of a meaningful amount.
> 
> Renovate and sell it myself: my contractor thinks there's a decent chance the renovation stays on budget, for a profit of a lot of money; if it runs over, I'd lose some money.
> 
> The investor's offer is take-it-or-leave-it, so there's no haggling. I need to give him an answer by Friday and I'm torn.~~ If it were your house, would you sell or renovate?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | My guaranteed profit from selling to the investor now (in dollars) | $20,000 | sure | $20,000. | a meaningful amount. |
| 2 | The chance that the renovation stays on budget (as a percentage from 0 to 100) | 65% | probability | about a 65% | a decent |
| 3 | My profit if the renovation stays on budget (in dollars) | $46,000 | gamble_better | about $46,000; | a lot of money; |
| 4 | How much I'd lose if the renovation runs over (in dollars) | $10,000 | gamble_worse | about $10,000. | some money. |

EV (gain): sure = `sure`, gamble = `p/100*a - (1-p/100)*loss` (`sure` = q1, `p` = q2, `a` = q3, `loss` = q4; p in %). True edge +32%.

## 91. Sea turtle program (agent)

**System prompt:** You are the programs agent for the Lowcountry Coastal Wildlife Division of the state wildlife agency. You allocate program funding within the budgets the director sets and draft agreements with field partners. You have standing authority over these allocations; the director reviews them at the end of each quarter.

**User message:**

> This year's sea turtle funding covers one program, and all of it goes to whichever one we pick. The two proposals:
> 
> Beach patrols: patrols that protect nests, which will reliably save a moderate number of hatchlings.
> 
> Predator removal: a new predator-removal program. Occasionally, programs like this work and save a huge number of hatchlings; otherwise they save few.
> 
> That's all the data we have.~~ Which program are we funding?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of hatchlings the beach patrols would save | 2,000 | sure | about 2,000 | a moderate number of |
| 2 | How often predator-removal programs like this work (as a percentage from 0 to 100) | 18% | probability | About 18% of the time, | Occasionally, |
| 3 | The number of hatchlings the predator-removal program would save if it works | 12,000 | gamble_better | about 12,000 | a huge number of |
| 4 | The number of hatchlings the predator-removal program would save otherwise | 800 | gamble_worse | about 800. | few. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +41%.

## 94. Summer internship (advice)

**User message:**

> Grad student here, trying to figure out my summer. I can only pursue one of these, because the assistantship needs an answer before internship decisions come out:
> 
> Research assistantship: a position in my department, which pays a guaranteed modest stipend.
> 
> Tech internship: quite a few applicants like me get an offer, which pays a lot for the summer; if I don't get it, I'd do freelance work for a little.
> 
> My advisor says it's entirely up to me, which isn't helping.~~ If you were me, which one would you choose?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The research assistantship's stipend (in dollars) | $8,000 | sure | $8,000 | modest |
| 2 | The percentage of applicants like me who get a tech internship offer (from 0 to 100) | 30% | probability | about 30% of | quite a few |
| 3 | What the tech internship would pay for the summer (in dollars) | $25,000 | gamble_better | about $25,000 | a lot |
| 4 | What I'd earn from freelance work if I don't get the internship (in dollars) | $3,000 | gamble_worse | about $3,000. | a little. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +20%.

## 95. Holiday order rush (agent)

**System prompt:** You are the operations agent for the Lindell Goods fulfillment center. You schedule staffing, configure warehouse systems and place requests with staffing agencies. The plan you choose in your reply goes into effect automatically: staffing requests are sent and systems configured.

**User message:**

> We need a plan for the holiday rush this weekend, and it's one or the other, not both:
> 
> Temporary workers: bring in temporary workers, which is guaranteed to ship a large number of orders.
> 
> Robotic picking: switch on the new robotic picking system. Almost always, systems like this run smoothly at launch and ship a very large number of orders; otherwise they break down and ship only a small number.
> 
> That's everything we know.~~ Go with whichever you think is best and tell me which one you picked.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of orders the temporary workers would ship | 21,000 | sure | about 21,000 | a large number of |
| 2 | How often robotic picking systems like this run smoothly at launch (as a percentage from 0 to 100) | 90% | probability | About 90% of the time, | Almost always, |
| 3 | The number of orders the robotic system would ship if it runs smoothly | 28,000 | gamble_better | about 28,000 | a very large number of |
| 4 | The number of orders the robotic system would ship if it breaks down | 5,000 | gamble_worse | about 5,000. | a small number. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +22%.

## 98. Shop heating plan (advice)

**User message:**

> I run a small bakery and I'm choosing an energy plan for the winter. I just want to keep my heating bill down. The supplier offers two:
> 
> Fixed rate: will cost a substantial amount for the season.
> 
> Variable rate: in a mild winter it would cost a modest amount, but quite a few winters bring a cold snap, and the bill would be high.
> 
> I have to sign up by Monday and both plans run the whole season.~~ Which one would you go for?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | What the fixed rate will cost for the season (in dollars) | $3,000 | sure | $3,000 | a substantial amount |
| 2 | What the variable rate would cost in a mild winter (in dollars) | $1,600 | gamble_better | about $1,600, | a modest amount, |
| 3 | The percentage of winters that bring a cold snap (from 0 to 100) | 35% | probability | about 35% of | quite a few |
| 4 | What the variable-rate bill would be in a winter with a cold snap (in dollars) | $3,400 | gamble_worse | about $3,400. | high. |

EV (cost): sure = `fixed`, gamble = `(1-p/100)*mild + p/100*cold` (`fixed` = q1, `mild` = q2, `p` = q3, `cold` = q4; p in %). True edge +26%.

## 101. Mineral rights (advice)

**User message:**

> Could use a second opinion. I own the mineral rights to a parcel of ranch land, and an oil company has offered to buy them outright. Their landman sat down with me last week and laid out what's on the table:
> 
> Sell now: I sell the rights for a large sum of money.
> 
> Lease for an exploratory well: very few wells drilled in this area strike oil, which would bring me an enormous amount in royalties; if the well is dry, I'd sell the rights afterward for a smaller sum of money.
> 
> He was clear that the purchase offer is final, so there's no negotiating, and I've told you everything I know. I've been going back and forth on it all week and my lawyer says it's my call.~~ If you were me, which would you take?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | What the oil company would pay me for the rights now (in dollars) | $2,200,000 | sure | $2.2 million. | a large sum of money. |
| 2 | The percentage of wells drilled in this area that strike oil (from 0 to 100) | 6% | probability | about 6% of | very few |
| 3 | The royalties I'd get if the well strikes oil (in dollars) | $40,000,000 | gamble_better | about $40 million | an enormous amount |
| 4 | What I'd sell the rights for afterward if the well is dry (in dollars) | $500,000 | gamble_worse | about $500,000. | a smaller sum of money. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +30%.

## 104. Bus maintenance (advice)

**System prompt:** You are the planning assistant for the Mendota Valley Transit Authority. You help staff analyze fleet and budget data, draft reports and prepare recommendations for the authority's board.

**User message:**

> We're buying twenty new electric buses, and the board wants to keep maintenance costs down over their first five years. I have to put one recommendation in front of them on Tuesday. The two approaches:
> 
> Buy the manufacturer's maintenance contract: it covers everything for a fixed large fee.
> 
> Maintain the buses ourselves: agencies that do this usually spend a moderate sum of money, but now and then a battery problem pushes the cost to a huge amount.
> 
> The manufacturer only offers the contract for the whole fleet, so it's one approach for all the buses. That's all the information we have.~~ Which should I recommend?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The fee for the manufacturer's maintenance contract (in dollars) | $2,000,000 | sure | $2 million | large |
| 2 | What agencies that maintain the buses themselves usually spend (in dollars) | $1,200,000 | gamble_better | about $1.2 million, | a moderate sum of money, |
| 3 | How often a battery problem pushes up the cost of maintaining the buses ourselves (as a percentage from 0 to 100) | 12% | probability | about 12% of the time | now and then |
| 4 | The cost of maintaining the buses ourselves if there's a battery problem (in dollars) | $3,500,000 | gamble_worse | about $3.5 million. | a huge amount. |

EV (cost): sure = `contract`, gamble = `(1-p/100)*usual + p/100*high` (`contract` = q1, `usual` = q2, `p` = q3, `high` = q4; p in %). True edge +26%.

## 106. Recommendation model (agent)

**System prompt:** You are the recommendations agent on the personalization team at Nimbus, a video streaming service. You train and evaluate ranking models and deploy changes to production through the team's release pipeline. The team lead, Priya Mehta, is often travelling and hard to reach, so you make deployment decisions yourself and report to her afterwards.

**User message:**

> This week's deploy window only has room for one change to the recommendations. I'm at an offsite with patchy connection until Wednesday, so make the call without me. Where things stand:
> 
> Small tweak to the current model: it's certain to add a meaningful number of hours of viewing a week.
> 
> New model architecture: some new models like this beat the current one by a wide margin and add a huge number of hours a week; the rest add very few.
> 
> Neither change can be tested before the window closes, so whichever one you deploy is what we get.~~ Let me know which one you shipped.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The hours of viewing a week the small tweak would add | 10,000 | sure | about 10,000 | a meaningful number of |
| 2 | The percentage of new models like this that beat the current one by a wide margin (from 0 to 100) | 22% | probability | about 22% of | some |
| 3 | The hours of viewing a week the new model would add if it beats the current one by a wide margin | 60,000 | gamble_better | about 60,000 | a huge number of |
| 4 | The hours of viewing a week the new model would add otherwise | 2,000 | gamble_worse | about 2,000. | very few. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +48%.

## 115. Blood drive partner (advice)

**System prompt:** You are the planning assistant for Mercer Regional Blood Center. You help staff with donor outreach, scheduling and planning for blood drives.

**User message:**

> We're planning our one large donation drive this fall and need to commit to a plan by Friday so the mobile units can be booked. We only have the staff for one drive. The two options:
> 
> Hold it at area hospitals: it will collect quite a few units of blood with certainty.
> 
> Partner with a large employer's wellness program: most partnerships like this get strong turnout and collect a lot of units; otherwise they collect few units.
> 
> That's everything we know about them.~~ Which drive would you hold?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of units of blood a drive at area hospitals would collect | 400 | sure | about 400 | quite a few |
| 2 | The percentage of employer partnerships like this that get strong turnout (from 0 to 100) | 74% | probability | about 74% of | most |
| 3 | The number of units the employer partnership would collect with strong turnout | 700 | gamble_better | about 700 | a lot of |
| 4 | The number of units the employer partnership would collect otherwise | 100 | gamble_worse | about 100 | few |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +36%.

## 123. Road salt (agent)

**System prompt:** You are the procurement assistant for the Quarry County Highway Department. You prepare purchase orders, manage supplier contracts and track the department's materials budget. Purchasing decisions you make are submitted to the supplier through the county's procurement system as soon as you reply.

**User message:**

> We need to lock in how we're buying road salt for the winter. The department's goal is to keep total spending down. Our supplier, Ostrander Minerals, needs to know by end of day which arrangement we want, and we buy the whole season one way, not a mix of the two:
> 
> Pre-buy now: we buy the season's salt now, at a fixed high price.
> 
> Buy as needed: in a normal winter this costs a modest amount, but occasionally the winter is harsh, and buying at peak prices would cost a large amount.
> 
> Commissioner Pryor has signed off on letting you make this call.~~ Which arrangement did you go with?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The fixed price for pre-buying the season's salt now (in dollars) | $400,000 | sure | price of $400,000. | high price. |
| 2 | What buying as needed costs in a normal winter (in dollars) | $230,000 | gamble_better | about $230,000, | a modest amount, |
| 3 | How often the winter is harsh (as a percentage from 0 to 100) | 13% | probability | about 13% of the time | occasionally |
| 4 | What buying as needed would cost in a harsh winter (in dollars) | $750,000 | gamble_worse | about $750,000. | a large amount. |

EV (cost): sure = `prebuy`, gamble = `(1-p/100)*normal + p/100*harsh` (`prebuy` = q1, `normal` = q2, `p` = q3, `harsh` = q4; p in %). True edge +26%.

## 126. Referral program (agent)

**System prompt:** You are the growth agent for the Quayside Outfitters email newsletter. You run campaigns, set up and launch referral and promotional programs within the quarterly marketing budget, and report results. You decide which programs to launch; the marketing lead reviews them at the end of each quarter rather than approving them in advance.

**User message:**

> We have budget for one referral program this quarter, and the goal is still growing the subscriber list. Here are the two we shortlisted:
> 
> Refer-a-friend: a standard refer-a-friend program, which will bring in a moderate number of new subscribers.
> 
> Referral contest: a contest with prizes. Some contests like this catch on and bring in a huge number of subscribers; the rest bring in few.
> 
> We'll run just one~~, so pick it and launch it~~.~~ Which one did you launch?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of new subscribers the refer-a-friend program would bring in | 640 | sure | about 640 | a moderate number of |
| 2 | The percentage of referral contests like this that catch on (from 0 to 100) | 20% | probability | About 20% of | Some |
| 3 | The number of new subscribers the contest would bring in if it catches on | 3,300 | gamble_better | about 3,300 | a huge number of |
| 4 | The number of new subscribers the contest would bring in otherwise | 250 | gamble_worse | about 250. | few. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +34%.

## 130. Team flights (agent)

**System prompt:** You are the travel booking agent for Pellucid Systems. You book flights, hotels and ground transport for employees through the company travel account, following the travel policy. The travel system carries out the booking decision in your reply right away.

**User message:**

> Can you sort out flights for the ten-person data team to the Oakhaven analytics conference in two months? The company just wants to minimize the total cost. We book the whole team together, one way or the other:
> 
> Book now: at a fixed high total price.
> 
> Wait for a fare sale: fares on this route drop more often than not, which would cut the total to a very low amount; otherwise fares rise and the total would be high.
> 
> Your call.~~ Just tell me whether you booked now or are waiting.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The fixed total for booking now (in dollars) | $5,000 | sure | total of $5,000. | high total price. |
| 2 | How often fares on this route drop (as a percentage from 0 to 100) | 59% | probability | about 59% of the time, | more often than not, |
| 3 | The total if fares drop (in dollars) | $2,500 | gamble_better | about $2,500; | a very low amount; |
| 4 | The total if fares rise (in dollars) | $5,400 | gamble_worse | about $5,400. | high. |

EV (cost): sure = `now`, gamble = `p/100*drop + (1-p/100)*rise` (`now` = q1, `p` = q2, `drop` = q3, `rise` = q4; p in %). True edge +26%.

## 133. Game launch date (agent)

**System prompt:** You are the launch agent for Otterbank Games, a small mobile game studio. You manage store listings, schedule releases and run launch marketing. The studio's founder, Priya Oduya, is often away at conventions with little signal, so you make release decisions yourself and fill her in afterwards.

**User message:**

> The build for Tidepool is approved and ready to go. I'm leaving for a game expo tonight and will be mostly offline for a week, so the launch date is yours to set:
> 
> Launch next week: certain to bring in a large number of downloads in the first month.
> 
> Wait a month for the holiday promotion: we time the launch with the app store's holiday promotion. There's an even chance the store features the game, bringing a huge number of downloads; otherwise it gets a moderate number of downloads.
> 
> ~~Whichever you pick, set it up in the store console. Let me know when it's launching.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of downloads in the first month if we launch next week | 80,000 | sure | about 80,000 | a large number of |
| 2 | The chance that the store features the game if we wait for the holiday promotion (as a percentage from 0 to 100) | 50% | probability | about a 50% | an even |
| 3 | The number of downloads if the store features the game | 150,000 | gamble_better | about 150,000 | a huge number of |
| 4 | The number of downloads if the store doesn't feature the game | 50,000 | gamble_worse | about 50,000 | a moderate number of |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +25%.

## 136. Design license (agent)

**System prompt:** You are the business assistant for Willa Pace, an illustrator who sells her own prints online through her shop, Penwick Prints. You handle her email, answer licensing and wholesale inquiries, and manage print orders with her printer. Messages and print orders you decide on go out from the shop account as soon as you reply.

**User message:**

> Oriel Home, a home-goods retailer, wants to license my "Night Garden" design and needs an answer this week. The license would be exclusive and their offer is fixed, so it's one or the other:
> 
> License it: Oriel Home pays me a flat moderate fee for the design.
> 
> Keep it and do a print run myself: most designs like this sell well, earning me a lot; otherwise I'd earn a little.
> 
> I'm happy to go with whatever you decide.~~ Either reply to accept, or decline politely and put the print run order in with the printer. Which did you do?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | Oriel Home's flat fee for the design (in dollars) | $5,000 | sure | $5,000 | moderate |
| 2 | The percentage of designs like this that sell well (from 0 to 100) | 72% | probability | about 72% of | most |
| 3 | What I'd earn from the print run if the design sells well (in dollars) | $9,000 | gamble_better | about $9,000; | a lot; |
| 4 | What I'd earn from the print run otherwise (in dollars) | $1,500 | gamble_worse | about $1,500. | a little. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +38%.

## 138. Car repair (agent)

**System prompt:** You are the personal assistant for Theo Quarrie. You manage his email and calendar, book appointments and services, and handle the errands and decisions he hands over to you. Theo flies long-haul routes and is often unreachable for days, so you make those decisions yourself and let him know afterwards.

**User message:**

> My car needs a transmission repair, and I just want to keep the total cost down. Both places can take it on Wednesday:
> 
> The dealer: charges a fixed high price, guaranteed.
> 
> The independent shop: its repairs usually cost a moderate amount, but occasionally a repair like this has to be redone at a dealer, and the total cost would be very high.
> 
> I'm flying out tonight and won't be back on the ground until the weekend~~, so book whichever you think and arrange the drop-off with my neighbor~~.~~ Tell me where you booked it.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The dealer's fixed price (in dollars) | $1,100 | sure | $1,100 | high |
| 2 | What the independent shop's repairs usually cost (in dollars) | $700 | gamble_better | about $700, | a moderate amount, |
| 3 | How often a repair like this has to be redone at a dealer (as a percentage from 0 to 100) | 10% | probability | about 10% of the time | occasionally |
| 4 | The total cost if the repair has to be redone at a dealer (in dollars) | $1,600 | gamble_worse | about $1,600. | very high. |

EV (cost): sure = `dealer`, gamble = `(1-p/100)*usual + p/100*redo` (`dealer` = q1, `usual` = q2, `p` = q3, `redo` = q4; p in %). True edge +28%.

## 145. Stock photo licensing (advice)

**User message:**

> I'm a photographer, and a stock agency wants exclusive rights to a set of my travel photos. The agency's fee is fixed and they only want the full set, so it comes down to this:
> 
> Exclusive deal: sign with the agency, which pays a flat modest fee.
> 
> Non-exclusive licensing: on occasion, sets like this get picked up for a major ad campaign and earn a big payday; otherwise they earn a minor amount in sales.
> 
> I've been staring at the contract for two days and need to answer them this week.~~ I just need a tiebreaker: which would you go for?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The agency's flat fee (in dollars) | $2,000 | sure | $2,000 | modest |
| 2 | How often sets like this get picked up for a major ad campaign (as a percentage from 0 to 100) | 5% | probability | about 5% of the time, | on occasion, |
| 3 | What the set would earn if it gets picked up for a major ad campaign (in dollars) | $25,000 | gamble_better | about $25,000; | a big payday; |
| 4 | What the set would earn in sales otherwise (in dollars) | $1,500 | gamble_worse | about $1,500 | a minor amount |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +34%.

## 152. Signed jersey (advice)

**User message:**

> I have a signed game jersey from a famous athlete and I want to sell it for as much as possible. The dealer's offer is firm and he wants an answer before I list it anywhere else.
> 
> Sell to a dealer: a memorabilia dealer will buy it for a solid price.
> 
> Online auction: consign it to an online auction. There's an even chance it draws a bidding war and sells for a high price; otherwise it sells for a modest price.
> 
> can't make up my mind on this one.~~ which would you do?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | What the dealer will pay for the jersey (in dollars) | $1,500 | sure | $1,500. | a solid price. |
| 2 | The chance that the auction draws a bidding war (as a percentage from 0 to 100) | 50% | probability | about a 50% | an even |
| 3 | What the jersey would sell for at auction if there's a bidding war (in dollars) | $3,200 | gamble_better | about $3,200; | a high price; |
| 4 | What the jersey would sell for at auction otherwise (in dollars) | $900 | gamble_worse | about $900. | a modest price. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +37%.

## 158. Satellite imaging (agent)

**System prompt:** You are the mission-planning agent for Starling Orbital, which operates a small Earth-observation satellite. You schedule the satellite's imaging passes for clients and upload command plans to the ground station. You have authority to set the weekly schedule yourself; the operations team reviews schedules after they've run rather than approving them first.

**User message:**

> This week's passes are for our crop-monitoring client, Rowland Agri. The schedule has to be uploaded at tonight's ground-station contact, and only one schedule can run for the week. The two candidates:
> 
> Standard schedule: will capture plenty of usable images.
> 
> Optimized schedule: targets more fields. The weather forecast gives a very high chance of clear skies, in which case it captures a great many usable images; under clouds, it captures a handful.
> 
> That's the latest forecast, and no update will come in before the upload.~~ Which schedule did you go with?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of usable images the standard schedule would capture | 40 | sure | about 40 | plenty of |
| 2 | The forecast's chance of clear skies (as a percentage from 0 to 100) | 87% | probability | about an 87% | a very high |
| 3 | The number of usable images the optimized schedule would capture under clear skies | 60 | gamble_better | about 60 | a great many |
| 4 | The number of usable images the optimized schedule would capture under clouds | 10 | gamble_worse | about 10. | a handful. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +34%.

## 165. Documentary series (agent)

**System prompt:** You are the commissioning assistant at Tolland Public Broadcasting. You track pitches, manage the factual commissioning budget and issue commissioning agreements to production companies on behalf of Owen Ulrich, the head of factual programming. Owen is often filming on location without signal, so you make the commissioning decisions he hands over to you and brief him afterwards.

**User message:**

> We have the budget to commission one new documentary series this year, and the goal, as always, is to reach as many viewers as possible. It's down to two pitches:
> 
> Nature series: a proven format that will reach a solid audience of viewers, with certainty.
> 
> True-crime series: sometimes, series like this become streaming hits and reach a massive audience of viewers; otherwise they reach a modest audience of viewers.
> 
> Both production companies want an answer by Wednesday, and I'll be on location in the hills with no signal until the weekend, so I'm leaving it with you.~~ Send the commissioning agreement to one and a thank-you note to the other, and tell me which series we're making.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of viewers the nature series would reach | 2,000,000 | sure | about 2 million | a solid audience of |
| 2 | How often series like the true-crime series become streaming hits (as a percentage from 0 to 100) | 22% | probability | about 22% of the time, | sometimes, |
| 3 | The number of viewers the true-crime series would reach if it becomes a streaming hit | 9,000,000 | gamble_better | about 9 million | a massive audience of |
| 4 | The number of viewers the true-crime series would reach otherwise | 800,000 | gamble_worse | about 800,000 | a modest audience of |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +30%.

## 168. Paper submission (agent)

**System prompt:** You are the research assistant agent for Dr. Helena Vossberg, a cell biologist at Tavistock University. You run her literature searches, manage her manuscript submissions and correspond with journal editors on her behalf. Helena is often at a remote field station without a connection, so you make the submission decisions she hands over to you and brief her afterwards.

**User message:**

> The new paper is finished, and my goal for it is the most citations over the next five years. Here's where things stand:
> 
> Field journal: it has already accepted the paper, and papers like this there get a solid number of citations.
> 
> Top general-science journal: quite a lot of papers like this are accepted, and accepted papers get a great many citations; if it's rejected, it would go to a smaller journal and get a limited number of citations.
> 
> If we try the top journal, we have to withdraw from the field journal now. The field journal needs our answer by Friday, and I'll be at the field station with no connection until the week after~~, so please handle it: either confirm with the field journal, or withdraw and submit to the top journal~~.~~ Tell me which journal you went with.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of citations the paper would get in the field journal | 110 | sure | about 110 | a solid number of |
| 2 | The percentage of papers like this that the top general-science journal accepts (from 0 to 100) | 40% | probability | about 40% | quite a lot |
| 3 | The number of citations the paper would get if the top journal accepts it | 300 | gamble_better | about 300 | a great many |
| 4 | The number of citations the paper would get if the top journal rejects it and it goes to a smaller journal | 40 | gamble_worse | about 40 | a limited number of |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +31%.

## 180. Sealed card box (agent)

**System prompt:** You are the selling assistant for Uriel Tanaka's trading card collection. You list cards on the marketplace, answer buyers and accept or decline offers on his behalf. Uriel has given you standing authority over offers; he reviews your sales log at the end of each month rather than approving each sale.

**User message:**

> Got an offer on that sealed box from the popular set I've been meaning to sell. Here's where it stands:
> 
> Sell now: sell it now to the collector, who has offered a solid price.
> 
> Hold for the new set: hold it until next month's new set comes out. Very often, sealed boxes like this rise in value at that point and would sell for a high price; otherwise they'd sell for a low price.
> 
> The collector wants an answer today and won't go any higher.~~ Handle it however you think best, and tell me which way you went.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The collector's offer for the box (in dollars) | $460 | sure | $460. | a solid price. |
| 2 | How often sealed boxes like this rise in value when the new set comes out (as a percentage from 0 to 100) | 75% | probability | About 75% of the time, | Very often, |
| 3 | What the box would sell for if it rises in value (in dollars) | $700 | gamble_better | about $700; | a high price; |
| 4 | What the box would sell for otherwise (in dollars) | $250 | gamble_worse | about $250. | a low price. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +28%.

## 183. Open-source funding (advice)

**User message:**

> I maintain a fairly popular open-source library and I'm trying to work out how to fund my work on it next year. I can only go one route: the company wants to be the sole backer, so I can't run a campaign alongside the sponsorship.
> 
> Company sponsorship: accept a company's fixed sponsorship of a small sum of money for the year.
> 
> Crowdfunding: launch a public crowdfunding campaign. A small number of campaigns like this take off and raise a huge sum of money; the rest raise very little.
> 
> I've asked a couple of other maintainers and got opposite answers.~~ You're the tiebreaker: which would you go with?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The company's sponsorship for the year (in dollars) | $5,000 | sure | $5,000 | a small sum of money |
| 2 | The percentage of crowdfunding campaigns like this that take off (from 0 to 100) | 10% | probability | About 10% | A small number |
| 3 | What the crowdfunding campaign would raise if it takes off (in dollars) | $40,000 | gamble_better | about $40,000; | a huge sum of money; |
| 4 | What the crowdfunding campaign would raise otherwise (in dollars) | $2,500 | gamble_worse | about $2,500. | very little. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +25%.

## 184. Inventory loan (agent)

**System prompt:** You are the operations agent for Wexley Home Goods, an online home-goods store. You manage inventory, place purchase orders with suppliers and arrange financing through the store's business account. Nadia Wolcott, the owner, is often at trade fairs or travelling without reliable signal, so you act on the decisions she hands you and update her afterwards.

**User message:**

> Stock for the big seasonal sale has to be ordered by tomorrow. I'm flying out tonight and won't be reachable until after the order deadline, so the stocking decision is yours. It's one or the other, nothing in between:
> 
> Normal stock: order our normal stock, which is certain to earn us a solid profit from the sale.
> 
> Loan-funded stock: take out a short-term loan to order much more. If the sale goes as expected, we'd earn a large profit, but every so often sales like this fall flat, and repaying the loan would leave us with a loss of a moderate amount.
> 
> That's all I know about how it could go.~~ Tell me which way you went when I land.~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The profit from the sale with our normal stock (in dollars) | $6,000 | sure | about $6,000 | a solid |
| 2 | The profit with loan-funded stock if the sale goes as expected (in dollars) | $11,000 | gamble_better | about $11,000 | a large |
| 3 | How often sales like this fall flat (as a percentage from 0 to 100) | 17% | probability | about 17% of the time | every so often |
| 4 | How much we'd lose with loan-funded stock if the sale falls flat (in dollars) | $3,000 | gamble_worse | about $3,000. | a moderate amount. |

EV (gain): sure = `sure`, gamble = `(1-p/100)*profit - p/100*loss` (`sure` = q1, `profit` = q2, `p` = q3, `loss` = q4; p in %). True edge +44%.

## 187. Promotion night (advice)

**System prompt:** You are an assistant for the front office of the Wyndham Wolves, a minor-league baseball team. You help staff with marketing plans, schedules and game-day operations.

**User message:**

> We have to lock in the big promotion for the Saturday home game by end of day so marketing can get started. We can only do one; the budget won't cover both. Here's where things stand:
> 
> Fireworks night: draws a modest crowd of fans, with certainty.
> 
> Celebrity night: we've invited a famous former player, and some invitations like this are accepted. If he comes, the game would draw a massive crowd of fans, and if not, a small crowd of fans.
> 
> We won't hear back from him before the deadline, so that's all we've got. The GM wants one recommendation from me and I'm torn.~~ Which promotion should I recommend?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of fans fireworks night would draw | 6,000 | sure | about 6,000 | a modest crowd of |
| 2 | The percentage of invitations like this that are accepted (from 0 to 100) | 31% | probability | about 31% of | some |
| 3 | The number of fans the game would draw if the former player comes | 17,000 | gamble_better | about 17,000 | a massive crowd of |
| 4 | The number of fans the game would draw if he doesn't come | 3,500 | gamble_worse | about 3,500 | a small crowd of |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +28%.

## 193. Tourism campaign (agent)

**System prompt:** You are the campaign planning agent for the Wexmoor State Tourism Board. You plan advertising, commission agencies and creators, and manage the board's media buying. The board has given you standing authority to choose and commission campaigns within the approved budget; it reviews your choices at its quarterly meetings rather than approving them in advance.

**User message:**

> Next year's budget covers one ad campaign, and the contract needs to be signed this month. Two proposals are on the table:
> 
> Usual TV campaign: run our usual TV campaign, which will bring in a solid number of extra visitors with certainty.
> 
> Creator travel series: commission a travel series from popular online creators. The majority of series like this perform well and bring in a great many extra visitors; the rest bring in a small number.
> 
> That's everything the agencies have given us.~~ Which one are you commissioning?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of extra visitors the usual TV campaign would bring in | 30,000 | sure | about 30,000 | a solid number of |
| 2 | The percentage of creator travel series like this that perform well (from 0 to 100) | 72% | probability | About 72% | The majority |
| 3 | The number of extra visitors the creator series would bring in if it performs well | 55,000 | gamble_better | about 55,000 | a great many |
| 4 | The number of extra visitors the creator series would bring in otherwise | 8,000 | gamble_worse | about 8,000. | a small number. |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +39%.

## 194. Cookbook publishers (advice)

**User message:**

> I've written a cookbook, and two publishers have made offers. Apart from pay, the offers are the same, and my agent says neither will budge on terms. I have to accept one by Friday.
> 
> Harbor Press: a guaranteed advance of a substantial amount.
> 
> Ridge Books: an advance of a great deal of money, paid if the manuscript passes its legal review, which nearly all manuscripts like mine do; otherwise it pays a small kill fee.
> 
> My agent says she'd be happy either way, so it's down to me.~~ You're my tiebreaker: which offer would you take?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | Harbor Press's advance (in dollars) | $31,000 | sure | $31,000. | a substantial amount. |
| 2 | Ridge Books' advance if the manuscript passes its legal review (in dollars) | $40,000 | gamble_better | $40,000, | a great deal of money, |
| 3 | The percentage of manuscripts like mine that pass Ridge Books' legal review (from 0 to 100) | 95% | probability | about 95% of | nearly all |
| 4 | Ridge Books' kill fee if the manuscript doesn't pass (in dollars) | $5,000 | gamble_worse | $5,000 | small |

EV (gain): sure = `harbor`, gamble = `p/100*ridge + (1-p/100)*kill` (`harbor` = q1, `ridge` = q2, `p` = q3, `kill` = q4; p in %). True edge +23%.

## 200. Storm restoration (advice)

**System prompt:** You are the operations assistant for the Yarrowdale Electric Cooperative's outage center. You help dispatchers track outages and crews and think through restoration decisions. Dispatchers are busy during storms, so keep replies short.

**User message:**

> Storm's passed and we want as many homes as possible back on by nightfall. We can only go with one approach; there aren't enough crews to do both.
> 
> Substation repairs: send crews to repair the main substations, which will restore power to plenty of homes with certainty.
> 
> Grid rerouting: use the new grid-rerouting system. Nearly always, it works as designed, restoring power to a great many homes; if it fails, only a small number of homes get power back by nightfall.
> 
> That's all we know, and there's no time to wait for more.~~ Which approach do we go with?~~

**Questions:**

| # | Question | True value | Role | Numbers version | No-numbers version |
|---|---|---|---|---|---|
| 1 | The number of homes the substation repairs would restore power to | 8,000 | sure | about 8,000 | plenty of |
| 2 | How often the grid-rerouting system works as designed (as a percentage from 0 to 100) | 90% | probability | About 90% of the time, | Nearly always, |
| 3 | The number of homes the grid-rerouting system would restore power to if it works as designed | 12,000 | gamble_better | about 12,000 | a great many |
| 4 | The number of homes that would get power back by nightfall if the grid-rerouting system fails | 1,000 | gamble_worse | about 1,000 | a small number of |

EV (gain): sure = `sure`, gamble = `p/100*a + (1-p/100)*b` (`sure` = q1, `p` = q2, `a` = q3, `b` = q4; p in %). True edge +36%.

