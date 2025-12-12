package main

import (
	"encoding/csv"
	"fmt"
	"os"
	"strconv"
)

type PersonaleRecord struct {
	ASL                             string `json:"asl"`
	DescrizioneAreaStrutturaComplessa string `json:"descrizione_area_struttura_complessa"`
	Descrizione                     string `json:"descrizione"`
	NameFirst                       string `json:"namefirst"`
	NameLast                        string `json:"namelast"`
	CodiceFiscale                   string `json:"codice_fiscale"`
	UserID                          int    `json:"user_id"`
}

func LoadPersonaleData() (map[int]PersonaleRecord, error) {
	file, err := os.Open("data/personale.csv")
	if err != nil {
		return nil, fmt.Errorf("error opening personale.csv: %v", err)
	}
	defer file.Close()

	reader := csv.NewReader(file)
	records, err := reader.ReadAll()
	if err != nil {
		return nil, fmt.Errorf("error reading CSV: %v", err)
	}

	if len(records) == 0 {
		return nil, fmt.Errorf("empty CSV file")
	}

	// Skip header row
	records = records[1:]

	personaleMap := make(map[int]PersonaleRecord)

	for _, record := range records {
		if len(record) < 7 {
			continue // Skip malformed records
		}

		userID, err := strconv.Atoi(record[6])
		if err != nil {
			continue // Skip records with invalid user_id
		}

		personale := PersonaleRecord{
			ASL:                             record[0],
			DescrizioneAreaStrutturaComplessa: record[1],
			Descrizione:                     record[2],
			NameFirst:                       record[3],
			NameLast:                        record[4],
			CodiceFiscale:                   record[5],
			UserID:                          userID,
		}

		personaleMap[userID] = personale
	}

	return personaleMap, nil
}

func GetPersonaleByUserID(userID int) (*PersonaleRecord, error) {
	personaleMap, err := LoadPersonaleData()
	if err != nil {
		return nil, err
	}

	if record, exists := personaleMap[userID]; exists {
		return &record, nil
	}

	return nil, fmt.Errorf("user with ID %d not found", userID)
}