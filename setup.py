from setuptools import setup, find_packages

setup(
    name="mimo-compliance-engine",
    version="1.0.0",
    description="AI-powered regulatory compliance engine using Xiaomi MiMo + Hermes Agent",
    author="Fatkhl",
    author_email="tokocrypto774@gmail.com",
    url="https://github.com/Fatkhl/mimo-compliance-engine",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "httpx>=0.27.0",
        "pyyaml>=6.0",
        "pydantic>=2.0",
    ],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Security",
        "Topic :: Office/Business :: Financial",
    ],
    keywords="compliance, gdpr, aml, kyc, mica, regulatory, ai, mimo, blockchain, web3",
)
