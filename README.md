# Password Strength Analyzer

A local web-based **Password Strength Analyzer** built as a Programming Fundamentals project. It evaluates password quality directly in the browser/local server by checking length, character variety, entropy, and common leaked passwords without sending sensitive inputs to external servers.

## Features
- **Real-Time Strength Rating:** Classifies passwords into strength levels (such as Weak, Medium, Strong) with a visual meter and score out of 100.
- **Entropy & Crack Time Estimation:** Displays password entropy in bits along with an estimated offline brute-force crack time.
- **Character & Leak Checks:** Highlights lowercase (`a-z`), uppercase (`A-Z`), numbers (`0-9`), special symbols (`!@#`), and checks against common leaked passwords.
- **Show / Hide Toggle:** Lets users toggle password visibility while typing.

## Project Structure
```text
Password-Strength-Analyzer/
└── Password streanth analyzer/
    ├── templates/
    │   └── index.html
    ├── static/
    │   ├── style.css
    │   └── script.js
    └── style.css
