# Methodology notes for InfraScope

## Data collection

InfraScope queries the GitHub REST API for repository metadata, contributor endpoint records, up to 300 recent commits, and up to 200 releases. It records the number of observed contributors, commit authors represented in the sample, the distribution of sampled commits by author, release timestamps, release count, and average gap between observed release dates. API caps, anonymous authors, and repository-specific release practices can affect measurements.

## Contributor concentration

For sampled author commit shares `p_i`:

- Top contributor share = `max(p_i)`.
- HHI concentration = `sum(p_i^2)`.

The HHI uses shares over the sampled commit set, not all historical commits. A higher top share/HHI indicates more concentration in this sample; it does not alone prove project fragility.

## Popularity-independent heuristic indicator

The prototype calculates a 0–100 score with these transparent components:

- Contributor breadth: `min(observed contributor endpoint count / 20, 1) * 30`.
- Contributor distribution: `max(0, 1 - sampled top-contributor share) * 35`.
- Release volume: `min(observed releases / 12, 1) * 20`.
- Release recency: 15 points if latest observed release is at most 180 days old; 10 points if 181–365 days; 5 points if 366–730 days; otherwise 0 points. If no release date is observed, this component is 0.

Stars and forks are excluded from this score and shown separately as popularity context. The thresholds and weights are provisional engineering choices for the prototype; they must be justified and frozen against the literature and project acceptance plan before formal evaluation.

## Continuity signal

The prototype labels scores of 70 or above as “Higher observed continuity signals”, 40–69.9 as “Mixed observed continuity signals”, and below 40 as “Lower observed continuity signals”. These labels are heuristic categories only. They are not calibrated probabilities and should not be described as a validated prediction or definitive adoption recommendation.

## Research limitations

The prototype does not establish causal relationships, project quality, security, governance health, or future maintenance. Low release volume may be normal for some project types. Contributor API results and recent-commit samples may not represent the whole maintainer community. Results should be presented as evidence to inform review, not as a standalone automated adoption decision.
