from setuptools import setup, find_packages

setup(
    name="simulacion-restaurante",
    version="1.0.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=["simpy", "numpy", "pandas", "matplotlib", "seaborn", "scipy"],
    python_requires=">=3.9",
)