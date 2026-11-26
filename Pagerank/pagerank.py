import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    corpus = crawl(sys.argv[1])
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    """
    Parse a directory of HTML pages and check for links to other pages.
    Return a dictionary where each key is a page, and values are
    a list of all other pages in the corpus that are linked to by the page.
    """
    pages = dict()

    # Extract all links from HTML files
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}

    # Only include links to other pages in the corpus
    for filename in pages:
        pages[filename] = set(
            link for link in pages[filename]
            if link in pages
        )

    return pages


def transition_model(corpus, page, damping_factor):
    """
    Return a probability distribution over which page to visit next.
    """

    distribution = {}
    pages = corpus.keys()
    n = len(pages)

    links = corpus[page]

    # Page with no outgoing links
    if len(links) == 0:
        for p in pages:
            distribution[p] = 1 / n
        return distribution

    for p in pages:
        distribution[p] = (1 - damping_factor) / n

    for linked_page in links:
        distribution[linked_page] += damping_factor / len(links)

    return distribution


def sample_pagerank(corpus, damping_factor, n):
    """
    Estimate PageRank values by sampling.
    """

    pagerank = {page: 0 for page in corpus}

    current_page = random.choice(list(corpus.keys()))

    pagerank[current_page] += 1

    for _ in range(n - 1):

        distribution = transition_model(
            corpus,
            current_page,
            damping_factor
        )

        pages = list(distribution.keys())
        probabilities = list(distribution.values())

        current_page = random.choices(
            pages,
            weights=probabilities,
            k=1
        )[0]

        pagerank[current_page] += 1

    for page in pagerank:
        pagerank[page] /= n

    return pagerank


def iterate_pagerank(corpus, damping_factor):
    """
    Compute PageRank values iteratively until convergence.
    """

    n = len(corpus)

    pagerank = {
        page: 1 / n
        for page in corpus
    }

    while True:

        new_ranks = {}

        for page in corpus:

            total = 0

            for possible_page in corpus:

                links = corpus[possible_page]

                if len(links) == 0:
                    total += pagerank[possible_page] / n

                elif page in links:
                    total += (
                        pagerank[possible_page]
                        / len(links)
                    )

            new_ranks[page] = (
                (1 - damping_factor) / n
                + damping_factor * total
            )

        converged = True

        for page in pagerank:
            if abs(new_ranks[page] - pagerank[page]) > 0.001:
                converged = False
                break

        pagerank = new_ranks

        if converged:
            break

    return pagerank


if __name__ == "__main__":
    main()
