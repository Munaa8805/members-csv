# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
this project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-11-25

### Added
- `read_members`, `iter_members` and `read_names` for reading member CSV files.
- `Member` dataclass with a `full_name` property and `extra` for unknown columns.
- `MembersCSVError`, `MissingColumnsError` and `InvalidRowError` exceptions.
- `members-csv` command-line tool with text, CSV and JSON output.
