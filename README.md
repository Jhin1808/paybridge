# PayBridge

A Django project exploring how a payment API can handle retries without charging twice. The work is in progress. The repository currently focuses on the development environment and application structure.

## Local development

The [Compose configuration](docker-compose.yml) defines a Django web service, PostgreSQL, Redis and Celery workers. Use local test values in `.env`.

```sh
git clone https://github.com/Jhin1808/paybridge.git
cd paybridge
cp .env.example .env
docker compose up --build -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

Open [Django admin](http://localhost:8000/admin/) or run `docker compose exec web pytest` to run the backend tests.

## Design questions

- How should the API recognize the same payment request after a timeout?
- How can two merchants use the same request identifier without seeing each other’s data?
- How should a refund appear in the ledger, and how can a failed notification be retried independently?

The [architecture notes](docs/ARCHITECTURE.md) describe the planned payment lifecycle, ledger and webhook delivery.

[MIT license](LICENSE)
