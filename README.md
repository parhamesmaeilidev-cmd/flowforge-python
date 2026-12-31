# FlowForge | Python workflow engine sample

[![Python Tests](https://github.com/parhamesmaeilidev-cmd/flowforge-python/actions/workflows/tests.yml/badge.svg)](https://github.com/parhamesmaeilidev-cmd/flowforge-python/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-3776AB?logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/Automated_Tests-10-22C55E)
![Dependencies](https://img.shields.io/badge/Dependencies-Standard_Library-0EA5E9)
![Architecture](https://img.shields.io/badge/Architecture-Graph_Based-8B5CF6)
![Status](https://img.shields.io/badge/Project-Portfolio_Sample-14B8A6)

[**Try the interactive demo**](https://parhamesmaeilidev-cmd.github.io/flowforge/#demo) · [Browser demo source](https://github.com/parhamesmaeilidev-cmd/flowforge) · [Test runs](https://github.com/parhamesmaeilidev-cmd/flowforge-python/actions)

A sales team wants to review orders worth **$150 or more**. What happens to an order worth exactly $150? What if someone swaps the two output wires in the visual editor?

This runnable example shows how FlowForge answers both questions. It uses the graph planner extracted from the desktop project, a small order-processing executor and six fictional orders. **Python 3.12 · standard library only · 10 tests.**

## Compare the browser and Python results

In the browser demo, select **Order totals**, then **Reset** and **Run flow**. Compare the two output totals with the terminal output below. The browser uses JavaScript and runs independently of this Python sample. Its discount and shipping templates are outside the scope of this repository.

## Run locally

Download or clone this repository, then open a terminal in the folder containing `demo.py`.

```sh
python demo.py
python -m unittest -v
```

On Windows, use `py -3.12` instead of `python` if needed.

```text
Priority orders: 3 | $597.00
Standard orders: 3 | $186.50
```

The $150 dock order goes to Priority because the comparison is inclusive. In [orders.flow.json](orders.flow.json), change `"term": "150"` to `"term": "200"` and run the demo again. Only the $267 monitor arm stays in Priority. Restore the original threshold before running the fixture tests.

## How it works

```mermaid
flowchart LR
 A[Orders] --> B[Quantity x price]
 B --> C{Total >= 150?}
 C -->|Yes| D[Priority]
 C -->|No| E[Standard]
```

- [planner.py](planner.py) checks node IDs, ports, connections and cycles before execution. It builds a dependency order rather than relying on the order in which nodes were saved. A target node can request only its upstream steps.
- [demo.py](demo.py) uses `Decimal` for money and reads the connected output port for each input. Swapping wires changes the result without changing a single label.
- [test_flow.py](test_flow.py) checks the threshold boundary, reversed branches, shuffled nodes, partial planning and invalid designs.

The planner caps designs at 20 nodes and allows one consumer per output. The demo executor supports the operations used by this template, not arbitrary workflows. Use the supplied trusted fixtures.

## Desktop project

![FlowForge workspace preview with eight workflow templates](workspace.png)

The full desktop application includes a visual workflow editor, local SQLite project storage, scheduled file processing and document OCR. The screenshot shows its sample preview. This repository contains a focused Python example, **not the desktop GUI, installer or complete commercial source**.

Personal project by [Parham Esmaeili](https://github.com/parhamesmaeilidev-cmd), developed with AI assistance. [Portfolio](https://parhamesmaeilidev-cmd.github.io/)
