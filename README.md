# VacancyFlow Engine

A modular, extensible data processing pipeline for collecting, transforming, and analyzing vacancy/job data from multiple sources. The system is built around a clean architecture using factories, strategy patterns, and stream-based processing.

## Overview

VacancyFlow Engine is an ETL-style system designed to:
- Collect vacancy data from multiple sources
- Normalize and filter job postings using pluggable strategies
- Process data as a stream (not fully loaded into memory)
- Integrate external APIs through a web parser
- Allow runtime configuration of sources and processing logic

## Architecture

Data Sources → Stream → Processing Strategy → Output + Statistics

## Core Components

### Data Sources
All sources implement a common interface `BaseDataSource`.

Supported sources:
- DemoVacancySource — generates synthetic test data
- JsonSource — reads vacancies from JSONL files
- WebParser — fetches external API data and converts it into internal format

Sources are created dynamically using DataSourceFactory.

### Domain Models

#### Vacancy
Represents a job posting:
- title
- description
- company
- salary
- metadata (source, timestamp, tags)

Includes comparison operators based on salary.

#### NormalizedVacancy
Processed version of Vacancy:
- lowercased and cleaned text
- word count calculation
- validity check

#### MetaData
Shared metadata:
- record_id
- source_name
- created_at
- tags

### Processing Strategies

All strategies implement ProcessingStrategy.

#### NormalizeStrategy
- Cleans text
- Filters invalid vacancies
- Converts Vacancy → NormalizedVacancy

#### FilterStrategy
- Filters vacancies by business rules (e.g. salary ≥ 1000)

Flow:
Vacancy → Strategy → Yield result

### Strategy Factory
- register(name, class)
- create(name)

Allows switching processing logic without code changes.

### Application Core

The Application class:
- Collects data from sources
- Streams vacancies
- Applies processing strategy
- Outputs results
- Builds statistics per source

### Web Parser

WebParser:
- Fetches external API data
- Transforms JSON into Vacancy format
- Saves JSONL file for later ingestion

Flow:
API → Transform → File → JsonSource

## Configuration

```python
self.sources = [
    {"type": "demo"},
    {"type": "json", "filepath": "./src/app/data/test.json"},
    {"type": "json", "filepath": "./src/app/data/web_data.json"},
]

self.strategy = "normalize"
Execution Flow
Load config
Register sources and strategies
Build sources via factory
Create processing strategy
Run pipeline
DataSourceFactory.register("demo", DemoVacancySource)
DataSourceFactory.register("json", JsonSource)

StrategyFactory.register("normalize", NormalizeStrategy)
StrategyFactory.register("filter", FilterStrategy)

sources = [
    DataSourceFactory.create(conf["type"], **params)
    for conf in config.sources
]

strategy = StrategyFactory.create(config.strategy)

processor = VacancyProcessor(strategy)

app = Application(sources=sources, processor=processor)

app.run()
Output Example

NormalizedVacancy #1
Title: python developer
Word count: 6
Source: Demo Vacancy Source
Valid: True

Statistics

Demo Vacancy Source: 3
JSON Vacancy Source: 120
web: 87

Design Patterns
Strategy Pattern
Factory Pattern
Pipeline Architecture
Dependency Injection
Extensibility

Add new source:

inherit BaseDataSource
implement get_data()
register in factory

Add new strategy:

inherit ProcessingStrategy
implement process()
register in factory
Use Cases
Job aggregation systems
ETL pipelines
Data preprocessing services
Vacancy analytics systems
Requirements
Python 3.10+
requests
Summary

VacancyFlow Engine is a modular pipeline system for processing vacancy data with flexible sources and interchangeable processing strategies.
