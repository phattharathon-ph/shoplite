## Summary
Gatewat Payment ระบบเก่าเข้าไม่ได้และไม่มีข้อมูลเลย เข้าไปตรวจสอบ Docker Compose, Nginx Config และ Process ของ Docker แต่ละตัว
## Impact
ไม่สามารถจ่ายเงินได้
## Timeline
02:13 น. ระบบแจ้งว่า gateway ของ payment เข้าไม่ได้
02:15 น. เริ่มการตรวจสอบและแก้ไข
02:30 น. ระบบกลับมาใช้งานได้
## Root Cause
File
    docker-compose.yml
        Config port, network ของ container Nginx ผิด
    ./nginx/defaut.conf
        Config port API ผิดโดยเข้าไปตรวจสอบใน Container netstat -lnp 
## Resolution
    docker-compose.yml
        network[forntend -> backend]
        container web map 8080:8080 to 8080:80
## Action Items
    เช็ค Procesc, Port, ต่างๆทั้งหมดให้ที
