# PMLS - ASSIGNMENT 2: Developing API For Excel

## Business Context
A skin clinic conducted a targeted marketing campaign reaching **10,000 customers**. The primary objective is to analyse which customer segments exhibit higher receptivity and likelihood to respond based on demographic attributes and historical purchasing behaviour. Insights derived from this analysis empower the clinic to optimise future marketing expenditures, personalise customer communications, and maximise overall return on campaign investment.

---

## Analytical Results & Segment Response Performance

### 1. Gender vs Campaign Response
| Gender Segment | Total Customers | Responders | Non-Responders | Response Rate (%) |
|:--------------:|:---:|:---:|:---:|:---:|
|   **Female**   | 6,007 | 2,629 | 3,378 | **43.77%** |
|    **Male**    | 3,993 | 1,361 | 2,632 | **34.08%** |

*Interpretation:* Female customers responded at a substantially higher rate (**43.77%**) compared to male customers (**34.08%**). Furthermore, female clients represent **60.07%** of the customer database, establishing them as the core audience for clinic offerings and product campaigns.

---

### 2. Age Group vs Campaign Response
| Age Group | Total Customers | Responders | Non-Responders | Response Rate (%) |
|:---------:|:---:|:---:|:---:|:---:|
|  **<30**  | 2,499 | 823 | 1,676 | **32.93%** |
| **30–50** | 4,992 | 2,349 | 2,643 | **47.06%** |
|  **>50**  | 2,509 | 818 | 1,691 | **32.60%** |

*Interpretation:* Customers aged **30–50** are the most receptive cohort with an outstanding **47.06%** response rate, accounting for **58.87%** of all total responders. Both younger (<30) and older (>50) segments demonstrate lower, almost identical response rates of **32.93%** and **32.60%**.

---

### 3. Purchase in Last Quarter vs Campaign Response
| Purchase Last Quarter | Total Customers | Responders | Non-Responders | Response Rate (%) |
|:---------------------:|:---:|:---:|:---:|:---:|
|        **Yes**        | 6,514 | 3,234 | 3,280 | **49.65%** |
|        **No**         | 3,486 | 756 | 2,730 | **21.69%** |

*Interpretation:* Recency of engagement is the single strongest binary discriminator of campaign receptivity. Customers active within the last quarter responded at **49.65%**, more than **2.29×** higher than inactive/dormant customers (**21.69%**).

---

### 4. Product Usage vs Campaign Response
| Unique Products Purchased (1 Year) | Total Customers | Responders | Non-Responders | Response Rate (%) |
|:----------------------------------:|:---:|:---:|:---:|:---:|
|              **1–4**               | 2,091 | 378 | 1,713 | **18.08%** |
|              **5–8**               | 3,703 | 1,425 | 2,278 | **38.48%** |
|               **>8**               | 4,206 | 2,187 | 2,019 | **52.00%** |

*Interpretation:* A direct positive linear relationship exists between product diversity and campaign conversion. Customers purchasing **>8** unique products demonstrated an exceptional **52.00%** conversion rate, whereas low-variety shoppers (1–4 products) converted at only **18.08%**.

---

### 5. Consolidated Multi-Dimensional Summary
|       Dimension       | Segment | Total Customers | Responders | Non-Responders | Response Rate (%) |
|:---------------------:|:---|:---:|:---:|:---:|:---:|
|        Gender         | Female | 6,007 | 2,629 | 3,378 | 43.77% |
|        Gender         | Male | 3,993 | 1,361 | 2,632 | 34.08% |
|       Age Group       | <30 | 2,499 | 823 | 1,676 | 32.93% |
|       Age Group       | 30–50 | 4,992 | 2,349 | 2,643 | 47.06% |
|       Age Group       | >50 | 2,509 | 818 | 1,691 | 32.60% |
| Purchase Last Quarter | Yes | 6,514 | 3,234 | 3,280 | 49.65% |
| Purchase Last Quarter | No | 3,486 | 756 | 2,730 | 21.69% |
|     Product Usage     | 1–4 | 2,091 | 378 | 1,713 | 18.08% |
|     Product Usage     | 5–8 | 3,703 | 1,425 | 2,278 | 38.48% |
|     Product Usage     | >8 | 4,206 | 2,187 | 2,019 | 52.00% |
