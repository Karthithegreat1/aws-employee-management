# AWS Employee Manager

A small Flask CRUD application (add, list, edit, delete employees) using MySQL. It is designed as a learning project for GitHub, Docker, Amazon EC2, Amazon RDS, Linux/Bash and later Terraform.

## Project structure

- `app.py`: Flask backend and database access
- `templates/`: HTML frontend
- `static/style.css`: styling
- `Dockerfile`: builds the application container
- `scripts/setup-ec2.sh`: installs Docker and Git on Amazon Linux 2023

## Required environment variables

`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, and `FLASK_SECRET_KEY`.

Never commit a real `.env` file or database password to GitHub.

## Run locally with Docker

Create a Docker network and MySQL container:

```bash
docker network create employee-net
docker run -d --name employee-db --network employee-net \
  -e MYSQL_ROOT_PASSWORD='UseAUniqueLocalPassword' \
  -e MYSQL_DATABASE=employees \
  mysql:8.0
```

Build and run the web application:

```bash
docker build -t employee-manager:v1 .
docker run -d --name employee-web --network employee-net -p 5000:5000 \
  -e DB_HOST=employee-db \
  -e DB_PORT=3306 \
  -e DB_USER=root \
  -e DB_PASSWORD='UseAUniqueLocalPassword' \
  -e DB_NAME=employees \
  -e FLASK_SECRET_KEY='replace-with-a-long-random-value' \
  employee-manager:v1
```

Open `http://localhost:5000`.

Check logs and database health:

```bash
docker logs employee-web
curl http://localhost:5000/health
```

Stop and remove the local containers:

```bash
docker rm -f employee-web employee-db
docker network rm employee-net
```

## AWS deployment outline

1. Create a VPC with a public subnet and private database subnets in at least two Availability Zones.
2. Attach an Internet Gateway and route the public subnet's default route (`0.0.0.0/0`) to it.
3. Launch EC2 in the public subnet with a public IPv4 address.
4. Put the RDS DB subnet group in the private subnets and set Public access to **No**.
5. EC2 security group: allow SSH (22) only from your current public IP; allow HTTP (80) only from your IP for initial testing.
6. RDS security group: allow MySQL (3306) only from the EC2 security group.
7. Clone this repository on EC2, build the Docker image, and run it with RDS environment variables.
8. For a real production deployment, add HTTPS, authentication, secrets management, backups, monitoring and security hardening.

## Important

This is an educational demo, not a production employee system. It has no login/authentication or CSRF protection. Do not enter real personal or salary data. Use a dedicated least-privilege database user instead of the RDS master account.
