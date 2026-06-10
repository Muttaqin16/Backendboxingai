CREATE TABLE User (
    user_id INT AUTO_INCREMENT,
    user_name VARCHAR(100) NOT NULL,
    user_email VARCHAR(100) NOT NULL UNIQUE,
    user_password VARCHAR(255) NOT NULL,
    token TEXT,
    PRIMARY KEY (user_id)
);

CREATE TABLE History (
    history_id INT AUTO_INCREMENT,
    user_id INT NOT NULL,
    prediction_name VARCHAR(150) NOT NULL,
    prediction TEXT NOT NULL,
    date DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (history_id),
    FOREIGN KEY (user_id) REFERENCES User(user_id) ON DELETE CASCADE
);