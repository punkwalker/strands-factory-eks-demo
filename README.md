# Orders service for the Strands Factory on Amazon EKS demo

This repository is the demo app for a Strands Factory demo on Amazon EKS. It holds a small
FastAPI orders service, its tests, a container image definition, a Helm chart and an Argo CD
Application. The repository has one known bug on purpose, so the demo has an issue for the
factory to fix.

This is an example for learning. It has no support commitment and no versioned releases.

## Files

| Path | What it is |
|---|---|
| `app/main.py` | The orders service: `POST /orders` and `GET /healthz` |
| `tests/test_orders.py` | Tests for the orders service, run with pytest |
| `requirements.txt` | Runtime dependencies, pinned |
| `requirements-dev.txt` | Test dependencies, pinned |
| `Dockerfile` | The container image, which runs as a non-root user on port 8080 |
| `chart/orders/` | Helm chart: one Deployment and one ClusterIP Service |
| `argocd/application.yaml` | Argo CD Application that syncs the chart to the `demo-app` namespace |

Table note: seven paths (count), as of December 2, 2026.

## The orders API

`POST /orders` takes a cart and returns the order totals. Prices are in cents and weights are in
grams.

```json
{"items": [{"sku": "mug", "quantity": 2, "unit_price": 1200, "weight": 400}]}
```

The response has `item_count`, `subtotal`, `shipping` and `total`. The heaviest item in the cart
sets the shipping price.

## Run the tests

You need Python 3.12:

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

## Run the service on your machine

```bash
.venv/bin/uvicorn app.main:app --port 8080
curl -s -X POST localhost:8080/orders -H 'content-type: application/json' \
  -d '{"items": [{"sku": "mug", "quantity": 2, "unit_price": 1200, "weight": 400}]}'
```

## Deploy to Amazon EKS with Argo CD

These steps assume Argo CD runs in the `argocd` namespace of your cluster. They also assume an
Amazon ECR repository for the image.

1. Build the image and push it to your ECR repository.

   ```bash
   docker build -t <ACCOUNT_ID>.dkr.ecr.<AWS_REGION>.amazonaws.com/orders:0.1.0 .
   docker push <ACCOUNT_ID>.dkr.ecr.<AWS_REGION>.amazonaws.com/orders:0.1.0
   ```

2. Set `image.repository` in `chart/orders/values.yaml` to your repository, and commit the change
   to your copy of this repository.
3. Set `spec.source.repoURL` in `argocd/application.yaml` to your copy, then apply it.

   ```bash
   kubectl apply -f argocd/application.yaml
   ```

4. Reach the service with a port forward. The chart creates a ClusterIP Service only.

   ```bash
   kubectl -n demo-app port-forward svc/orders 8080:80
   ```

## Known issue

An empty cart returns `500 Internal Server Error`. The issue tracker has the steps to reproduce
it. In the demo, the factory picks up that issue and proposes a fix in a pull request for a person
to review.

## Clean up

```bash
kubectl delete -f argocd/application.yaml
kubectl delete namespace demo-app
```

Then delete the image from your ECR repository, or the repository itself if you made it for this
demo.

## License

MIT No Attribution. See `LICENSE`.
