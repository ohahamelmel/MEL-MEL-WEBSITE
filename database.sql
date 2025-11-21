-- MySQL schema for HikeBook Cebu
-- Create database (optional)
CREATE DATABASE IF NOT EXISTS hiking_app CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE hiking_app;

-- Hikes table
CREATE TABLE IF NOT EXISTS hikes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  slug VARCHAR(64) NOT NULL UNIQUE,
  name VARCHAR(120) NOT NULL,
  location VARCHAR(120) NOT NULL,
  difficulty VARCHAR(64) NOT NULL,
  duration_hours_min INT NOT NULL,
  duration_hours_max INT NOT NULL,
  price INT NOT NULL,
  description TEXT NOT NULL,
  image_url VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

-- Bookings table
CREATE TABLE IF NOT EXISTS bookings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  hike_id INT NOT NULL,
  customer_name VARCHAR(120) NOT NULL,
  customer_email VARCHAR(160) NOT NULL,
  date DATE NOT NULL,
  guests INT NOT NULL,
  total_price INT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_bookings_hike FOREIGN KEY (hike_id) REFERENCES hikes(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Seed hikes (derived from your provided list)
INSERT INTO hikes (slug, name, location, difficulty, duration_hours_min, duration_hours_max, price, description, image_url) VALUES
('op','Osmeña Peak','Dalaguete','Easy to Moderate',1,3,450,'The highest point in Cebu, offering a stunning 360-degree view of jagged hills and the coastline. Great for sunrise hikes.','/static/images/osmena_peak.jpg'),
('sp','Sirao Peak (Mt. Kan-Irag)','Busay, Cebu City','Moderate',3,5,550,'A famous beginner trail known for panoramic views of Metro Cebu and the nearby Sirao Flower Garden.','/static/images/sirao_peak.jpg'),
('mm','Mt. Mago','Carmen/Danao','Easy',2,4,600,'A tri-boundary mountain known for its gentle rolling hills and frequent sea of clouds. A perfect, relaxing hike.','/static/images/mt_mago.jpg'),
('cp','Casino Peak','Dalaguete','Easy',1,1,400,'A short, steep scramble offering views of the unique \"Chocolate Hills\"-like formations in Southern Cebu.','/static/images/casino_peak.jpg'),
('mn','Mt. Naupa','City of Naga','Easy',1,2,350,'The highest peak in Naga City, popular for easy day-hikes, camping, and excellent sunset watching.','/static/images/mt_naupa.jpg'),
('mnl','Mt. Manunggal','Balamban','Challenging',5,7,750,'Historically significant as the crash site of President Ramon Magsaysay\'s plane. Features rugged, steep terrain and dense forest trails.','/static/images/mt_manunggal.jpg'),
('('my','Mt. Babag/RCPI Towers Traverse (Cebu City)','A classic Cebu City training climb, this trek features consistently steep ascents from the jump-off (often via Napo/Guadalupe) to the ridge where the towers stand, rewarding hikers with sweeping Metro Cebu views. make it shorter','/static/images/mt.Babag.jpg'),
('kp','Kandungaw Peak','Dalaguete/Badian','Moderate',2,3,500,'An epic ridge hike featuring multiple thrilling viewpoints and breathtaking vistas of the Dalaguete mountain range.','/static/images/kandungaw_peak.jpg'),
('ml','Mt. Lanaya','Alegria','Challenging',4,6,650,'A coastal peak in Alegria known for its challenging, rocky ascent and spectacular views of the Tañon Strait. Ideal for experienced hikers.','/static/images/mt_lanaya.jpg');


