"""Generate public demo inputs after installing the project."""
from pathlib import Path

from cpi_nowcasting.synthetic import generate_synthetic_dataset

if __name__ == "__main__":
    print(generate_synthetic_dataset(Path(__file__).resolve().parent / "synthetic_data"))
