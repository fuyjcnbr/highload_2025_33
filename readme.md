

## Сборка контейнера с rest сервисом

```commandline
docker build --no-cache --squash -t highload_2025_33 -f service/Dockerfile ./service
```

## Запуск docker-compose

```commandline
docker compose -f docker-compose.yml up --force-recreate
```


## Проверяем, что сервис работает

```commandline
curl --header "Content-Type: application/json" \
  --request GET \
  http://localhost:8223/health
```

в /get_test_data специально добавлена высокая вероятность 500 ошибки


## Запускаем нагрузку через locust

http://localhost:8089/



## Смотрим на dashboard'ы и alert'ы в grafana


http://localhost:3000/dashboards

http://localhost:3000/alerting/list

алёрты специально сделаны с 0 порогом, чтобы можно было убедиться, что они работают






