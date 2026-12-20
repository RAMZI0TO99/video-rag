"""Run the request boundary without model assets, Docker, or a vector database."""

from pydantic import ValidationError

from app.core.schemas import SearchRequest


def main() -> None:
    examples = [
        {"query": "TARGET PRESSURE 42 PSI", "top_k": 5},
        {"query": "a chart", "top_k": -1},
    ]

    for payload in examples:
        try:
            request = SearchRequest(**payload)
        except ValidationError as error:
            print(f"REJECTED {payload}: {error.errors()[0]['msg']}")
        else:
            print(f"ACCEPTED query={request.query!r} top_k={request.top_k}")


if __name__ == "__main__":
    main()
