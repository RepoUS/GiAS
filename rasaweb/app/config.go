package main

import (
	"encoding/json"
	"io/ioutil"
	"log"
	"os"
)

type Config struct {
	Server             ServerConfig       `json:"server"`
	Rasa               RasaConfig         `json:"rasa"`
	Log                LogConfig          `json:"log"`
	PredefinedQuestions []PredefinedQuestion `json:"predefined_questions"`
	UI                 UIConfig           `json:"ui"`
}

type ServerConfig struct {
	Port string `json:"port"`
	Host string `json:"host"`
}

type RasaConfig struct {
	URL     string `json:"url"`
	Timeout int    `json:"timeout"`
}

type LogConfig struct {
	Level string `json:"level"`
	File  string `json:"file"`
}

type PredefinedQuestion struct {
	ID       string `json:"id"`
	Text     string `json:"text"`
	Title    string `json:"title"`
	Question string `json:"question"`
	Category string `json:"category"`
	Order    int    `json:"order"`
}

type UIConfig struct {
	WelcomeMessage string `json:"welcome_message"`
}

func LoadConfig() *Config {
	configPath := "config/config.json"

	if _, err := os.Stat(configPath); os.IsNotExist(err) {
		log.Printf("Config file not found at %s, using defaults", configPath)
		return getDefaultConfig()
	}

	data, err := ioutil.ReadFile(configPath)
	if err != nil {
		log.Printf("Error reading config file: %v, using defaults", err)
		return getDefaultConfig()
	}

	var config Config
	if err := json.Unmarshal(data, &config); err != nil {
		log.Printf("Error parsing config file: %v, using defaults", err)
		return getDefaultConfig()
	}

	return &config
}

func getDefaultConfig() *Config {
	return &Config{
		Server: ServerConfig{
			Port: "8080",
			Host: "localhost",
		},
		Rasa: RasaConfig{
			URL:     "http://localhost:5005",
			Timeout: 30,
		},
		Log: LogConfig{
			Level: "info",
			File:  "log/app.log",
		},
		PredefinedQuestions: []PredefinedQuestion{
			{
				ID:       "help_general",
				Text:     "Come posso aiutarti?",
				Title:    "Ottieni informazioni generali sulle funzionalità disponibili",
				Question: "Come puoi aiutarmi?",
				Category: "generale",
				Order:    1,
			},
			{
				ID:       "activities_plan_a",
				Text:     "Attività Piano A",
				Title:    "Visualizza le attività associate al piano A",
				Question: "Quali attività ha il piano A?",
				Category: "piani",
				Order:    2,
			},
			{
				ID:       "activities_plan_b",
				Text:     "Attività Piano B",
				Title:    "Visualizza le attività associate al piano B",
				Question: "Quali attività ha il piano B?",
				Category: "piani",
				Order:    3,
			},
			{
				ID:       "contact_info",
				Text:     "Contatti",
				Title:    "Informazioni per contattare il supporto tecnico",
				Question: "Come posso contattare il supporto?",
				Category: "generale",
				Order:    4,
			},
		},
		UI: UIConfig{
			WelcomeMessage: "Sono Gi, il tuo assistente virtuale. Come posso aiutarti a utilizzare al meglio il sistema Gisa?",
		},
	}
}