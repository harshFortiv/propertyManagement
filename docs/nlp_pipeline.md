# NLP Pipeline

The text normalizer feeds currency, location, amenity, date and configuration parsers to `RequirementExtractor`. Indian units are converted to INR: thousand=1,000, lakh=100,000 and crore=10,000,000. Extraction confidence is the fraction of supported preference fields found, not a fixed value.
