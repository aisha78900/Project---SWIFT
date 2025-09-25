# MediCat Dataset Summary

The MediCat dataset is a collection of medical images, captions, subfigure-subcaption annotations, and inline textual references. It was created by AllenAI to address challenges in figure retrieval and figure-to-text alignment in medical literature.

## Key Characteristics:

*   **Size**: 217,000 images extracted from 131,000 open-access biomedical papers.
*   **Content**: Each entry includes:
    *   Medical images.
    *   Associated captions.
    *   Inline references from the original text (available for 74% of figures).
    *   Manually annotated subfigures and subcaptions for a subset of figures.
*   **Source**: Figures and captions are extracted from open-access articles in PubMed Central, and corresponding reference text is derived from S2ORC.
*   **Structure**: The dataset is organized into two main folders:
    *   `images`: Contains all the image files.
    *   `annotations`: Contains all the annotation files in JSON format, providing metadata and relationships between images, captions, and text.

## Relevance for SWIFT:

MediCat's rich collection of medical images with associated textual information (captions, inline references) makes it highly relevant for integrating visual content into the SWIFT platform. The JSON annotations will be crucial for programmatically linking images to relevant medical concepts and topics within the generated articles.

