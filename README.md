# Airline Recommendation Prediction: MLOps Project

> Predict whether a passenger would recommend an airline from the written review alone.

![Status](https://img.shields.io/badge/status-data%20pipeline-yellow.svg)

**Current stage:** EDA, problem statement and feature selection are done. The data pipeline is next.

---

## Table of Contents

- [Overview](#overview)
- [Data](#data)
- [Problem Statement](#problem-statement)
- [Exploratory Data Analysis](#exploratory-data-analysis)
- [Roadmap](#roadmap)
- [Contact](#contact)
- [Acknowledgements](#acknowledgements)

## Overview

Free text feedback can be ambiguous. A model that reads a review and predicts whether the passenger would recommend the airline can help customer experience teams score that feedback and spot rising dissatisfaction.

The project will grow into an end-to-end MLOps system covering data versioning, training, deployment, monitoring and retraining.

## Data

Skytrax airline reviews from [skytrax_reviews_data](https://github.com/lndip/skytrax_reviews_data), about 156,000 reviews from 2002 to 2026.

- Reviews are self-reported, so they do not represent all passengers.
- The source site is closed, so no new reviews will arrive. Production data will be simulated by replaying reviews in date order.

## Problem Statement

**Binary text classification:** given the written text of an airline review, predict whether the passenger recommends the airline.

| Item | Decision |
|---|---|
| Feature | Review text |
| Target | `recommended` (yes/no) |
| Excluded as features | Category ratings, `average_rating`, `rating_band` and all metadata |
| Used for splitting only | `date_submitted` |

Ratings are excluded because they are given together with the recommendation and would leak the answer. The goal is also to score feedback that has no ratings.

## Exploratory Data Analysis

Initial EDA is complete.

<!-- Add your findings here: class balance, review length, missing text, reviews per year, and the notebook path. -->

## Roadmap

### Scoping
- [x] Initial data EDA
- [x] Problem statement
- [x] Feature selection

### Data pipeline (next)
- [ ] Repository skeleton
- [ ] Bronze, Silver, Gold
- [ ] Version the stages with DVC

### Modelling
- [ ] TF-IDF + logistic regression baseline
- [ ] MLflow tracking and model registry
- [ ] DistilBERT candidate
- [ ] Prefect training flow with champion promotion

### Deployment
- [ ] Flask + Gunicorn API in Docker
- [ ] Batch inference

### Monitoring and continuous training
- [ ] Prometheus and Grafana
- [ ] Drift monitoring on replayed reviews
- [ ] Automated retraining and model reload

## Contact

**Maintainer:** [lndip](https://github.com/lndip)

## Acknowledgements

- [Skytrax / AirlineQuality.com](https://www.airlinequality.com/), original source of the reviews
- [MarkPhamm/skytrax_reviews_data](https://github.com/MarkPhamm/skytrax_reviews_data), data models