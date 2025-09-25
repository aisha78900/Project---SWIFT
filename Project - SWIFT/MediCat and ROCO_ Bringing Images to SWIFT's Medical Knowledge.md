# MediCat and ROCO: Bringing Images to SWIFT's Medical Knowledge

Imagine SWIFT as a super-smart assistant that turns complicated medical textbooks into easy-to-read, bullet-point summaries. Until now, these summaries were just text. To make them even better, we're adding pictures!

This is where **MediCat** and **ROCO** come in:

## MediCat: The General Medical Image Library

*   **What it is**: Think of MediCat as a huge digital library of medical images (like X-rays, scans, and photos) taken from thousands of open-access medical papers. Each image comes with its original caption and notes about where it was mentioned in the paper.
*   **Why it's important for SWIFT**: It provides a vast collection of general medical images that can be used across all SWIFT modules (Clinical Practice, Radiology, Guidelines). If a SWIFT article talks about a specific condition or anatomical part, MediCat helps us find a relevant picture to go with it.
*   **How it plugs in**: We'll process all the images and their descriptions from MediCat and store them in a special image database. When SWIFT creates an article, it will look through this database to find the best images that match the text, making the articles much more visual and easier to understand.

## ROCO: The Radiology Image Specialist

*   **What it is**: ROCO is another large collection of medical images, but it specializes specifically in **radiology images** (like CT scans, MRIs, and X-rays). What makes it special is that it also links these images to specific medical terms and concepts (using something called UMLS mappings).
*   **Why it's important for SWIFT**: It's incredibly valuable for our SWIFT-R (Radiology) module. If a radiology report or article is being generated, ROCO ensures we can find highly specific and relevant imaging examples. The linked medical terms help us find exactly the right image for a given diagnosis or finding.
*   **How it plugs in**: Similar to MediCat, ROCO's images and their detailed medical links will be added to our image database. When SWIFT-R is creating an article, it will use these links to precisely match radiology images to the specific medical findings and concepts being discussed, providing accurate visual context for radiologists and clinicians.

## In Simple Terms: Bringing Text and Pictures Together

Both MediCat and ROCO act as our visual knowledge base. When SWIFT is writing an article, it now doesn't just generate text; it also asks: "What pictures would make this clearer?" It then searches through these two massive image collections, intelligently picks the most relevant ones based on the medical topic, and embeds them directly into the article. This transforms SWIFT's output from text-only summaries into rich, multimedia medical insights, making them even more useful for quick decision-making in healthcare.

