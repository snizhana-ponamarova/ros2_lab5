# Лабораторна робота №5

Фізична симуляція та тестування поведінки робота в Gazebo.

Виконала: Понамарьова Сніжана.

## Проєкт

У роботі використано ROS 2 Jazzy, Gazebo Harmonic та пакет ros_gz_bridge. Створено модель мобільного робота з двома ведучими колесами та пасивною опорою. Модель зберігається у файлі lab5_world.sdf і не потребує завантаження зовнішніх ресурсів Gazebo Fuel.

Файл bridge.yaml містить налаштування передачі швидкості через /cmd_vel, координат через /odom та часу симуляції через /clock. Файл simulation.launch.py запускає Gazebo та міст. Аргумент headless визначає наявність графічного вікна.

Вузол motion_test.py зчитує координату X, надсилає лінійну швидкість 0,2 м/с протягом 3 секунд симуляції, зупиняє робота та перевіряє зміну координати за допомогою assert. Очікуване переміщення становить 0,6 м, допустима похибка 0,05 м. Положення надходить з фізичної моделі, а не задається безпосередньо тестовим вузлом.

## Запуск у Docker Desktop

PowerShell у папці ros2_lab5:
```powershell
docker build -t ros2-lab5 .
docker run -dit --name ros2-lab5 -v "${PWD}:/ros2_ws" ros2-lab5
docker exec -it ros2-lab5 /ros_entrypoint.sh bash
```

Перший термінал усередині контейнера:
```bash
cd /ros2_ws
colcon build
source install/setup.bash
ros2 launch lab5_sim simulation.launch.py headless:=true
```

Другий термінал PowerShell:
```powershell
docker exec -it ros2-lab5 /ros_entrypoint.sh bash
```

Усередині контейнера:
```bash
cd /ros2_ws
source install/setup.bash
ros2 topic list
ros2 topic echo /odom --once
ros2 run lab5_sim motion_test
echo $?
```

Результат TEST PASSED та код завершення 0 означають, що виміряне переміщення потрапило в допустимий інтервал від 0,55 до 0,65 м. Фактичні координати виводяться під час запуску.

Для повторного запуску вже створеного контейнера достатньо виконати docker start ros2-lab5. Перед завершенням роботи треба зупинити симуляцію клавішами Ctrl+C.

З графічним інтерфейсом (за наявності налаштованого графічного середовища Linux):
```bash
ros2 launch lab5_sim simulation.launch.py headless:=false
```

## Документація

Gazebo Harmonic: https://gazebosim.org/docs/harmonic/

ROS 2 та Gazebo: https://github.com/gazebosim/ros_gz
