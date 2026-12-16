# ECO346 Assignment 2 - FA24-BED-051

Countries: Israel (focus), Romania, West Bank and Gaza, Chile, Chad, Pakistan.

Run: `pip install numpy pandas matplotlib scipy statsmodels` then `python code/assignment2.py`

## Question 1: Ranking the world three ways

World ranks of Israel: I1 = 45, I2 = 46, I3 = 41

![figure1_slopegraph](figures/figure1_slopegraph.svg)

The extra indicator moved the ranks more. Changing the formula shifted my countries by 4 places at most. Adding women working moved some by 10 or more (Pakistan 116 to 128, West Bank and Gaza 98 to 110). The five original items already rise and fall together, so mixing them a different way gives almost the same order. Women working is almost unrelated to them, so it brings in new information and reshuffles countries.

A reader shouldn't assume that a rank is a fixed fact or that it shows the size of the gaps. It depends on which items and which formula someone picked. In the crowded middle, a tiny score difference can mean many places.

## Question 2: How the indicators move together

Least correlated indicator: women's labour force participation

![figure2a_heatmap](figures/figure2a_heatmap.svg)

![figure2b_profiles](figures/figure2b_profiles.svg)

Women working stands apart. Its link with every other indicator is close to zero (between −0.07 and 0.13), while the other seven are strongly linked.

Chad breaks the pattern. It is the the poorest of my six on almost everything, yet its women-working score is not low. Pakistan and West Bank and Gaza break it the other way, with low women working for their income level.

Small multiples make it easy to compare the shape of each country's profile and to spot the one bar that doesn't fit. They make it hard to compare exact values across countries, because the bars sit in separate panels. They also get crowded if you add more countries. also adding Women working brings in new information and reshuffles countries

## Question 3: Israel, four views

Base year: 1973. Average annual growth, 1950-2022: 2.92%

![figure3_israel](figures/figure3_israel.svg)

The log chart is better for growth because it shows percent change: a straight line means steady growth, and a flatter line means slower growth. The dollar chart (a) is nearly straight, so Israel added a similar number of dollars each year. But the log chart (b) is steep, then flatter. So the percentage growth slowed, from roughly 5% a year before 1973 to under 2% after.

1973 is the usual break point in growth studies, the end of the fast post-war boom, so it splits the story into before and after. A different base year only moves where the line equals 100 and rescales the numbers. The shape stays the same.

The two trend lines differ at the end because both are weakest at the edges. The moving average has fewer years to use and stops at 2020. The HP trend has data on only one side and runs to 2022, so a shock like 2020 pulls it.

## Question 4: World trajectories

Doubling year (Israel): 1964. SD of log GDP per capita, six countries: 0.79 (1950), 1.27 (2022)

![figure4a_trajectories](figures/figure4a_trajectories.svg)

![figure4b_event_time](figures/figure4b_event_time.svg)

![figure4c_sigma](figures/figure4c_sigma.svg)

They moved apart, and more than the world did. The gap between my six went from 0.79 to 1.27, a rise of 0.48. The world went from 0.94 to 1.27, a rise of 0.33. Both ended at 1.27, but my six started lower and spread out more.

Event time shows what happened around the same milestone, the year each country's income first doubled. Israel (1964) and Romania (1965) got there early, Pakistan in 1983, Chile in 1992 and Chad only in 2010. The calendar chart (4a) hides this timing. The clearest thing 4b shows is Chad: after its doubling in 2010, its line rises only slightly and then falls below where it started at year 0.

Six countries are too few because one country can swing the result, like Chad stalling. My six were assigned by registration number, so they are not a random sample of the world. With so few, you can't tell a real pattern from chance.
