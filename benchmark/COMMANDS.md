# Useful commands

## Run Quent

From your Sirius source checkout, pass the full `quent/` trace directory.

```bash
pixi run quent /absolute/path/to/quent
```

## Tunnel Quent to your laptop

With Quent running on the cluster, run this on your laptop and leave it open.

```bash
ssh -L 8080:localhost:8080 sgs-gpu01
```

Open <http://localhost:8080> in your laptop’s browser.
