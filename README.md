# Skyfold — Autonomous Flight With a Single Neuron

How far can a single artificial neuron fly? In Skyfold, three sensor readings and four learned parameters determine whether a pixel-art bird flaps or glides. Watch it navigate a changing course, then pause and step through a decision.

## Run Skyfold

Use Python 3.10 or newer with a graphical desktop. The neuron uses the Python standard library. The game uses [pygame-ce](https://pyga.me/).

```sh
git clone https://github.com/quietforge-dev123/skyfold-single-neuron.git
cd skyfold-single-neuron
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 watch_bird.py --spacing
```

On Windows, use `py -3` to create the environment, activate it with `.venv\Scripts\Activate.ps1` in PowerShell, then use `python` for the remaining commands.

**Press Space to start.** The neuron controls every movement. The live panel shows the three measurements, flap score, threshold and current decision.

| Key | Action |
| --- | --- |
| Space or P | Play or pause |
| S | Advance one simulation step and pause |
| L | Toggle the colored sensor guides |
| R | Reset the course and pause |
| I | Reopen NeuronScope when connected |
| Esc | Quit |

With `--spacing`, each gap center is drawn independently from 135–465 px, and consecutive leading edges are 230–330 px apart. Omit the flag for independent heights with fixed 266 px spacing. Use `--classic` for a fixed first gap and subsequent heights within 135 px of the previous center. Add `--seed 30000` to repeat a course on reset.

## One decision per step

The simulation runs at 60 steps per game second. Positions increase downward. Each reading is divided by a fixed scale before inference.

| Guide | Measurement | Input |
| --- | --- | --- |
| Blue | Horizontal distance from the bird’s center to the next pipe’s leading edge, clamped at zero | `x1 = distance / 300` |
| Pink | Gap center minus bird height in screen coordinates, positive when the gap is below the bird | `x2 = offset / 600` |
| Gold | Vertical velocity in pixels per second, positive when falling | `x3 = velocity / 480` |

[The controller](brain.py) loads three weights and one bias from [the saved model](bird_model_original.json). There are no hidden layers.

```text
z = x1 × w1 + x2 × w2 + x3 × w3 + bias
flap_score = 1 / (1 + exp(-z))
```

The sigmoid maps the weighted sum plus bias to a score between 0 and 1. The bird flaps when the score is **at least 0.9** and glides otherwise. The threshold is a separate setting. Raising it makes the bird wait for stronger evidence before flapping.

## How the neuron learned

Skyfold used behavioral cloning. An automated teacher projected nine steps of motion under gravity and labeled a flap if the bird would be at least 52 px below the gap center. Ten flights supplied a sensor vector and a binary action for each step.

Only 3,054 of 106,630 examples were flaps. A balancing experiment resampled those examples with replacement until flaps and glides were equally common. Each training run minimized binary cross-entropy with per-example stochastic gradient descent over 100 shuffled epochs at a learning rate of 0.1. The release includes the original-distribution model for inference. The teacher, training scripts and datasets are separate development materials.

## Experimental results

These are reported development results. Training accuracy measures agreement with the teacher on training examples. Mean score counts pipes passed when the neuron controls the bird and its actions affect the readings it sees next.

**Dataset comparison** · Classic rules, threshold 0.5, 100 games per model, seeds 5000–5099, capped at 100 pipes per game.

| Training set | Examples | Training accuracy | Mean pipes |
| --- | ---: | ---: | ---: |
| Balanced | 207,152 | 99.05% | 12.31 |
| Original | 106,630 | 99.32% | 37.29 |

**After threshold tuning** · Original model, threshold 0.9, 100 games per course type, capped at 1,000 pipes per game.

| Course | Seeds | Mean pipes | Games reaching cap |
| --- | --- | ---: | ---: |
| Classic | 20000–20099 | 1,000.00 | 100/100 |
| Independent heights | 30000–30099 | 583.44 | 31/100 |
| Independent heights and spacing | 30000–30099 | 243.57 | 3/100 |

The two tables use different seeds and stopping points. Reaching the cap says nothing about how long a flight would have continued. Independent heights allow much larger jumps between gaps, and tighter spacing can leave less time to recover. Individual runs and environments can give different results.

## Optional NeuronScope

The game and its sensor overlays work on their own. If you have a trusted local copy of NeuronScope containing `neuronscope.py` and `NeuronScope.html`, pass its directory explicitly.

```sh
python3 watch_bird.py --spacing --scope ../NeuronScope
```

The inspector opens in a browser and samples the live inputs and output. It shows each input × weight, the sum, bias and sigmoid calculation. The browser can lag behind the game by several steps. A missing or unusable installation at startup leaves the game running with its built-in sensors. Keep the local viewer URL private.

## Project information

See the [MIT license](LICENSE), [dependency notices](NOTICE.md), [security policy](SECURITY.md) and [educational disclaimer](DISCLAIMER.md).
