-- phpMyAdmin SQL Dump
-- version 2.11.6
-- http://www.phpmyadmin.net
--
-- Host: localhost
-- Generation Time: Apr 02, 2025 at 04:42 PM
-- Server version: 5.0.51
-- PHP Version: 5.2.6

SET SQL_MODE="NO_AUTO_VALUE_ON_ZERO";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;

--
-- Database: `valunteer_assistance`
--

-- --------------------------------------------------------

--
-- Table structure for table `admin`
--

CREATE TABLE `admin` (
  `username` varchar(20) NOT NULL,
  `password` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

--
-- Dumping data for table `admin`
--

INSERT INTO `admin` (`username`, `password`) VALUES
('admin', 'admin');

-- --------------------------------------------------------

--
-- Table structure for table `booking`
--

CREATE TABLE `booking` (
  `id` bigint(20) unsigned NOT NULL auto_increment,
  `user_id` bigint(20) unsigned NOT NULL,
  `volunteer_id` bigint(20) unsigned NOT NULL,
  `valunteer_name` varchar(225) default NULL,
  `service` varchar(255) NOT NULL,
  `status` enum('pending','accepted','rejected','completed') default 'pending',
  `created_at` timestamp NOT NULL default CURRENT_TIMESTAMP,
  `task` text,
  PRIMARY KEY  (`id`),
  KEY `user_id` (`user_id`),
  KEY `volunteer_id` (`volunteer_id`)
) ENGINE=InnoDB  DEFAULT CHARSET=latin1 AUTO_INCREMENT=39 ;

--
-- Dumping data for table `booking`
--

INSERT INTO `booking` (`id`, `user_id`, `volunteer_id`, `valunteer_name`, `service`, `status`, `created_at`, `task`) VALUES
(35, 1, 2, 'ram', 'Medical Service', 'completed', '2025-04-01 09:15:46', 'Need Tablets for fever'),
(36, 1, 1, 'sam', 'Medical Service', 'completed', '2025-04-01 11:00:15', 'some water'),
(37, 1, 1, 'sam', 'Medical Service', 'pending', '2025-04-02 17:12:49', 'I want some tablets for headache'),
(38, 2, 1, 'sam', 'Medical Service', 'pending', '2025-04-02 17:21:32', 'I want some medicine to pain relief');

-- --------------------------------------------------------

--
-- Table structure for table `recp_register`
--

CREATE TABLE `recp_register` (
  `id` bigint(20) unsigned NOT NULL auto_increment,
  `name` varchar(100) default NULL,
  `email` varchar(255) default NULL,
  `phone` varchar(15) default NULL,
  `gender` varchar(100) default NULL,
  `address` varchar(400) default NULL,
  `city` varchar(100) default NULL,
  `username` varchar(100) default NULL,
  `password` varchar(225) default NULL,
  `created_at` timestamp NOT NULL default CURRENT_TIMESTAMP,
  PRIMARY KEY  (`id`),
  UNIQUE KEY `id` (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB  DEFAULT CHARSET=latin1 AUTO_INCREMENT=3 ;

--
-- Dumping data for table `recp_register`
--

INSERT INTO `recp_register` (`id`, `name`, `email`, `phone`, `gender`, `address`, `city`, `username`, `password`, `created_at`) VALUES
(1, 'vicky', 'kishore@gmail.com', '6379572469', 'male', '234566', 'chennai', 'vicky', '1234', '2025-03-27 11:33:06'),
(2, 'Rakshan', 'kishore@gmail.com', '6379572469', 'male', 'Vadapalani, Chennai', 'chennai', 'rakshan', '1234', '2025-04-02 17:20:30');

-- --------------------------------------------------------

--
-- Table structure for table `reviews`
--

CREATE TABLE `reviews` (
  `id` bigint(20) unsigned NOT NULL auto_increment,
  `task_id` bigint(20) unsigned NOT NULL,
  `recipient_id` bigint(20) unsigned NOT NULL,
  `volunteer_id` bigint(20) unsigned NOT NULL,
  `rating` int(10) unsigned default NULL,
  `comments` text,
  `created_at` timestamp NOT NULL default CURRENT_TIMESTAMP,
  PRIMARY KEY  (`id`),
  KEY `task_id` (`task_id`),
  KEY `recipient_id` (`recipient_id`),
  KEY `volunteer_id` (`volunteer_id`)
) ENGINE=InnoDB  DEFAULT CHARSET=latin1 AUTO_INCREMENT=2 ;

--
-- Dumping data for table `reviews`
--

INSERT INTO `reviews` (`id`, `task_id`, `recipient_id`, `volunteer_id`, `rating`, `comments`, `created_at`) VALUES
(1, 35, 1, 2, 5, 'He done a great job', '2025-04-02 10:42:32');

-- --------------------------------------------------------

--
-- Table structure for table `val_register`
--

CREATE TABLE `val_register` (
  `id` bigint(20) unsigned NOT NULL auto_increment,
  `name` varchar(100) default NULL,
  `email` varchar(255) default NULL,
  `phone` varchar(15) default NULL,
  `gender` varchar(100) default NULL,
  `address` varchar(400) default NULL,
  `city` varchar(100) default NULL,
  `username` varchar(100) default NULL,
  `password` varchar(225) default NULL,
  `created_at` timestamp NOT NULL default CURRENT_TIMESTAMP,
  `status` int(11) default '0',
  `photo_path` varchar(255) default NULL,
  `service` varchar(255) default NULL,
  PRIMARY KEY  (`id`),
  UNIQUE KEY `id` (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB  DEFAULT CHARSET=latin1 AUTO_INCREMENT=3 ;

--
-- Dumping data for table `val_register`
--

INSERT INTO `val_register` (`id`, `name`, `email`, `phone`, `gender`, `address`, `city`, `username`, `password`, `created_at`, `status`, `photo_path`, `service`) VALUES
(1, 'sam', 'sam@gmail.com', '6379572469', 'female', 'chatiram', 'chennai', 'sam', '1234', '2025-03-28 17:18:16', 1, 'photo_1_female.jpg', 'Medical Service'),
(2, 'ram', 'ram@gmail.com', '09677874082', 'male', 'chatiram', 'chennai', 'ram', '1234', '2025-03-28 22:35:48', 1, 'photo_2_male.jpg', 'Medical Service');

--
-- Constraints for dumped tables
--

--
-- Constraints for table `booking`
--
ALTER TABLE `booking`
  ADD CONSTRAINT `booking_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `recp_register` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `booking_ibfk_2` FOREIGN KEY (`volunteer_id`) REFERENCES `val_register` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `reviews`
--
ALTER TABLE `reviews`
  ADD CONSTRAINT `reviews_ibfk_1` FOREIGN KEY (`task_id`) REFERENCES `booking` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `reviews_ibfk_2` FOREIGN KEY (`recipient_id`) REFERENCES `recp_register` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `reviews_ibfk_3` FOREIGN KEY (`volunteer_id`) REFERENCES `val_register` (`id`) ON DELETE CASCADE;
