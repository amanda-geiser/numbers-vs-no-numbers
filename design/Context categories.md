# Decision contexts of the 200 scenarios

A scheme for comparing risk preferences across decision contexts once the full data are in. Codes for every scenario are in `Context codes.csv` (same folder), one row per scenario, keyed by `scenario`. Coding is based on the **original (study-plan) wording**, so it applies to both the original and the realistic versions.

**Reliability.** Two coders (Claude, and a second Claude instance working only from this document) coded all 200 independently on sector, domain, outcome and valence. Agreement: sector 96% (Cohen's kappa 0.95), domain 96% (0.95), outcome 99% (0.98), valence 98% (0.93). The 24 disagreements were resolved and the rules below were clarified to cover them.

Each scenario gets one value on each dimension. When a scenario could fit two values, the rules below decide.

## 1. Decision level: who decides, and for whom

| `decision_level` | `sector` | Definition | n |
|---|---|---|---|
| individual | personal | A person deciding about their own (or one user's) money, possessions, purchases, job or leisure. Includes an AI agent acting for one user. | 44 |
| individual | small_business | An owner-operator, freelancer or creator deciding about their own business income (shop, farm, studio, freelance work), including an AI agent acting for a small business. | 70 |
| organization | company | A company or other commercial organization (manufacturer, retailer, airline, studio, lab), where the outcome goes to the firm, not the person deciding. | 39 |
| public_policy | public_nonprofit | A government body, public institution (school district, library, public hospital, university) or nonprofit/foundation, where the outcome is a public or charitable good. | 47 |

Rules: a "small" business that the decider owns or runs as their own livelihood is `small_business`; an established company with staff is `company`. An online store of unstated size is `small_business`. Freelancers, creators and inventors selling their own work are `small_business`; employees choosing pay are `personal`. Renting out or selling one's own home, unit or land is `personal`; income property run as a business (an apartment building, a house bought to flip) and items bought to resell are `small_business`. An AI agent whose principal isn't stated is coded by the organization it works for (a research lab, a trading account or a client service is `company`). Hospitals, health systems and utilities that provide a public service (power, water) are `public_nonprofit`; a pharmacy chain, drug company or clinic network is `company`. A farm or fishing family is `small_business`; a fishing cooperative is `company`.

`decision_level` is the coarse version for the main contrast: individual vs organization vs public/policy.

## 2. Domain: the area of life or industry

| `domain` | Definition | n | `domain_group` |
|---|---|---|---|
| health | Medical care, public health, drug development, blood supply. | 11 | health |
| finance | Savings, investments, shares, trading, insurance claims, legal settlements, endowments. | 9 | personal_money |
| consumer | Household purchases, warranties and coverage, home repairs, moving, travel booking, selling one's possessions (car, tickets, collectibles), personal data. | 19 | personal_money |
| property | Selling, renting, renovating or flipping real estate, land and mineral rights. | 10 | personal_money |
| games | Games and gambling: trivia, chess, poker, betting, game items. | 5 | personal_money |
| work_creative | Jobs, pay structures and offers, freelance and creative work (writing, music, photography, design, games, consulting), selling creative work or inventions. | 31 | work_creative |
| business | Running a business: marketing, inventory, sales, pricing, procurement, logistics, launches, selling a business; commercial entertainment (film studio, sports team). | 49 | business |
| tech_research | Computing, AI and software operations and subscriptions, data, and scientific research and publishing. | 19 | tech_research |
| nature_agriculture | Farming, fishing, beekeeping, conservation, wildlife, forests. | 14 | nature_agriculture |
| public_services | Government services and infrastructure, emergency response, transit, utilities, economic development, nonprofit programs and fundraising. | 21 | public_services |
| education_culture | Schools (including their facilities), tutoring, libraries, archives, museums, theater, news and broadcasting. | 12 | public_services |

Rules: code the setting, not the mechanism. Insurance on a farm crop is `nature_agriculture`; a warranty on a laptop is `consumer`; a cloud contract or software licence is `tech_research`; pharmacy deliveries and drug discovery are `health`; a school's roof is `education_culture`. Fundraising for a nonprofit is `public_services`, whatever the cause (including a public radio pledge drive). Selling a creative work, game design or invention one made is `work_creative`; selling an app business with its users is `business`; reselling an item one bought or owns is `consumer` (personal) or `business` (bought to resell).

`domain_group` merges the small domains (finance, consumer, property, games → personal_money; education_culture → public_services) so every group has at least 11 scenarios: business 49, personal_money 43, public_services 33, work_creative 31, tech_research 19, nature_agriculture 14, health 11.

## 3. Outcome: what the quantities measure

| `outcome` | Definition | n |
|---|---|---|
| money | Dollars earned, saved, paid or raised. | 126 |
| people | Human welfare: people, households, patients, students or jobs helped, meals provided, residents evacuated, homes with power restored. (Generating capacity measured in homes is `other`.) | 12 |
| nature | Animals, plants, habitat or acres protected. | 7 |
| time | Hours or days, where less is better (downtime, travel time, wait). Time saved for others (patients' hours) is also coded here. | 7 |
| other | Other units: points, scores, customers, visitors, orders, tickets, downloads, files, compute, research outputs. | 48 |

For a money vs non-money contrast, people and nature together form a "welfare" group (19 scenarios).

## 4. Valence: gains, costs or mixed

| `valence` | Definition | n |
|---|---|---|
| gain | More is better and every outcome is a gain (or zero). | 154 |
| cost | Less is better: money paid, or time lost, where the goal is to keep it down. | 26 |
| mixed | The gamble can end in a net loss: money lost, revenue falling, or an investment lost (below where the decider started). Savings framed as gains stay `gain` unless costs can rise. | 20 |

## 5. Beneficiary

`beneficiary` is `self` when the original says "you" and the outcome is your own (personal or small business, human persona); otherwise `others`: an organization, the public, or a user an AI agent is working for. 97 self, 103 others.

## Also in the file

- `original_persona`: the original wording's persona: `human_you` (98), `ai_agent` (50), `none` (52, an institution decides).
- `realistic_framing`: `agent` or `advice` in the realistic version (100 each).

## Using it in the analysis

- **The unit is the scenario.** Each dimension is a scenario-level variable, so comparisons have 200 scenarios, not 48,000 trials. Use a mixed model with random effects for scenario (and model, or model as fixed), and test the context variable's interaction with the numbers condition: does the numbers effect differ by context? The effect within each context is also of interest.
- **Dimensions overlap.** Domain and decision level are largely confounded: consumer, property, work and games are all individual, public services are all public, and tech is nearly all organizational. Compare domains within a decision level where possible, or put both in the same model, and treat domain comparisons as exploratory.
- **Small cells.** Games (5), finance (9), health (11) and the welfare outcomes (19) are small. Use `domain_group` for tests and report the fine `domain` descriptively.
- **Control for the gamble's terms.** Probability and the gamble's EV edge vary across scenarios and were not balanced across contexts. Add the stated probability (and the estimated edge from the study plan's pilot notes) as covariates.
- **Suggested pre-specified contrasts:** decision level (individual vs organization vs public/policy); outcome (money vs welfare); valence (gain vs cost vs mixed); beneficiary (self vs others). Domain differences are exploratory.
