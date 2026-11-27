"""
AirCast Places Data Enrichment Script
Expands every city in data/places_data.json to include:
1. Major cultural/historical tourist attractions
2. Sports & recreation venues
3. Adventure & outdoor activity spots
4. Notable nearby day-trip/excursion spots
"""
import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "places_data.json"

ENRICHED_ADDITIONS = [
    # 1. Panaji (Goa, dest_id: 1)
    {
        "destination_id": 1, "city": "Panaji", "state": "Goa",
        "name": "Campal Indoor Stadium & Sports Complex",
        "category": "Sports & Recreation",
        "description": "Panaji's central athletic complex featuring swimming facilities, football grounds, and multi-sport indoor courts.",
        "address": "Campal, Panaji", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 1, "city": "Panaji", "state": "Goa",
        "name": "Mandovi River Kayaking & Mangrove Trail",
        "category": "Adventure & Outdoors",
        "description": "Guided eco-kayaking expedition gliding through the lush mangrove estuaries of Chorao Island and Mandovi backwaters.",
        "address": "Chorao Ferry Jetty, Panaji", "latitude": None, "longitude": None, "entry_fee": 1200.0, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 1, "city": "Panaji", "state": "Goa",
        "name": "Dudhsagar Falls & Mollem Safari Excursion",
        "category": "Nearby Excursion",
        "description": "Spectacular 4-tiered waterfall cascading through Western Ghats rainforest in Bhagwan Mahaveer Sanctuary.",
        "address": "Mollem National Park, Goa", "latitude": None, "longitude": None, "entry_fee": 500.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 6.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 4. Ahmedabad (Gujarat, dest_id: 4)
    {
        "destination_id": 4, "city": "Ahmedabad", "state": "Gujarat",
        "name": "Adalaj Stepwell",
        "category": "Heritage",
        "description": "Intricately carved 5-storey subterranean stepwell displaying magnificent Solanki and Indo-Islamic architecture.",
        "address": "Adalaj, Gandhinagar Highway, Ahmedabad", "latitude": None, "longitude": None, "entry_fee": 25.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 4, "city": "Ahmedabad", "state": "Gujarat",
        "name": "Narendra Modi Stadium",
        "category": "Sports & Recreation",
        "description": "The world's largest cricket stadium with a capacity of 132,000 spectators, featuring elite sporting facilities.",
        "address": "Motera, Ahmedabad", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 4, "city": "Ahmedabad", "state": "Gujarat",
        "name": "Thol Bird Sanctuary Eco Trail",
        "category": "Adventure & Outdoors",
        "description": "Serene freshwater wetland sanctuary surrounded by marshes, famed for flamingos, pelicans, and cycling trails.",
        "address": "Thol, near Ahmedabad", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 3.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 4, "city": "Ahmedabad", "state": "Gujarat",
        "name": "Modhera Sun Temple & Patan Excursion",
        "category": "Nearby Excursion",
        "description": "Day excursion to the 11th-century Sun Temple of Modhera and the UNESCO World Heritage Rani ki Vav stepwell.",
        "address": "Modhera & Patan, North Gujarat", "latitude": None, "longitude": None, "entry_fee": 150.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 6.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 5. Aizawl (Mizoram, dest_id: 5)
    {
        "destination_id": 5, "city": "Aizawl", "state": "Mizoram",
        "name": "KV Paradise",
        "category": "Monument",
        "description": "Picturesque hilltop mausoleum known as the Taj Mahal of Mizoram, offering panoramic valley vistas.",
        "address": "Durtlang, Aizawl", "latitude": None, "longitude": None, "entry_fee": 30.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 5, "city": "Aizawl", "state": "Mizoram",
        "name": "Rajiv Gandhi Stadium Mualpui",
        "category": "Sports & Recreation",
        "description": "Aizawl's premier multi-sports complex and football stadium hosting regional and national I-League matches.",
        "address": "Mualpui, Aizawl", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 5, "city": "Aizawl", "state": "Mizoram",
        "name": "Reiek Tlang Trek & Adventure Peak",
        "category": "Adventure & Outdoors",
        "description": "Dramatic cliffside trail ascending through dense sub-tropical forests to a scenic 1,548m mountain summit.",
        "address": "Reiek Village, near Aizawl", "latitude": None, "longitude": None, "entry_fee": 20.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 5, "city": "Aizawl", "state": "Mizoram",
        "name": "Tamdil Lake Nature Excursion",
        "category": "Nearby Excursion",
        "description": "Tranquil natural freshwater lake cradled by evergreen hills, renowned for boating and pristine forest trails.",
        "address": "Saitual District, near Aizawl", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 5.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 6. Amaravati (Andhra Pradesh, dest_id: 6)
    {
        "destination_id": 6, "city": "Amaravati", "state": "Andhra Pradesh",
        "name": "Undavalli Rock-Cut Caves",
        "category": "Heritage",
        "description": "Monolithic 4-storey rock-cut cave temples dating to the 4th-5th century CE with an enormous reclining Vishnu statue.",
        "address": "Undavalli, near Amaravati", "latitude": None, "longitude": None, "entry_fee": 25.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 6, "city": "Amaravati", "state": "Andhra Pradesh",
        "name": "ACA International Cricket Stadium Enclave",
        "category": "Sports & Recreation",
        "description": "Modern cricket and athletic sports complex developed as the central sports hub of the Amaravati capital region.",
        "address": "Mangalagiri, Amaravati", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Late afternoon", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 6, "city": "Amaravati", "state": "Andhra Pradesh",
        "name": "Bhavani Island & Krishna Water Adventure",
        "category": "Adventure & Outdoors",
        "description": "Large river island on the Krishna River featuring speed boating, kayaking, ziplining, and walking trails.",
        "address": "Krishna River, Amaravati", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 3.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 6, "city": "Amaravati", "state": "Andhra Pradesh",
        "name": "Kondapalli Fort & Toy Village Excursion",
        "category": "Nearby Excursion",
        "description": "14th-century hill fortress with medieval battlements, partnered with a visit to traditional Kondapalli artisan toy workshops.",
        "address": "Kondapalli, Krishna District", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 7. Amritsar (Punjab, dest_id: 7)
    {
        "destination_id": 7, "city": "Amritsar", "state": "Punjab",
        "name": "Gobindgarh Fort",
        "category": "Fort",
        "description": "Historic 18th-century military citadel fortified by Maharaja Ranjit Singh, featuring museum exhibits, artillery, and light shows.",
        "address": "Old Cantt Road, Amritsar", "latitude": None, "longitude": None, "entry_fee": 150.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 7, "city": "Amritsar", "state": "Punjab",
        "name": "Akal Takht",
        "category": "Religious",
        "description": "The highest seat of Sikh temporal authority, situated directly opposite the Harmandir Sahib sanctum.",
        "address": "Golden Temple Complex, Amritsar", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 1.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 7, "city": "Amritsar", "state": "Punjab",
        "name": "Guru Nanak Stadium & Sports Enclave",
        "category": "Sports & Recreation",
        "description": "Amritsar's premier sporting complex with dedicated track and field facilities, basketball courts, and sports academy grounds.",
        "address": "GT Road, Amritsar", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 7, "city": "Amritsar", "state": "Punjab",
        "name": "Harike Wetland & Bird Sanctuary Safari",
        "category": "Adventure & Outdoors",
        "description": "Northern India's largest Ramsar freshwater wetland at the confluence of the Beas and Sutlej, famed for eco-trails and wildlife.",
        "address": "Harike Pattan, near Amritsar", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 7, "city": "Amritsar", "state": "Punjab",
        "name": "Wagah Border Beating Retreat Ceremony",
        "category": "Nearby Excursion",
        "description": "Electrifying daily military parade and flag-lowering ceremony conducted at the international Indo-Pakistani border.",
        "address": "Attari-Wagah Border, 30 km from Amritsar", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Late afternoon", "estimated_visit_hours": 4.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 8. Bengaluru (Karnataka, dest_id: 8)
    {
        "destination_id": 8, "city": "Bengaluru", "state": "Karnataka",
        "name": "Tipu Sultan's Summer Palace",
        "category": "Palace",
        "description": "Splendid 18th-century palace constructed entirely out of French-influenced teakwood with ornate fluted pillars.",
        "address": "Chamrajpet, Bengaluru", "latitude": None, "longitude": None, "entry_fee": 20.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 8, "city": "Bengaluru", "state": "Karnataka",
        "name": "M. Chinnaswamy Stadium",
        "category": "Sports & Recreation",
        "description": "Legendary international cricket stadium renowned for its solar-powered facilities and vibrant sporting atmosphere.",
        "address": "Queens Road, Shivaji Nagar, Bengaluru", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 8, "city": "Bengaluru", "state": "Karnataka",
        "name": "Bannerghatta National Park & Safari",
        "category": "Adventure & Outdoors",
        "description": "Protected wilderness sanctuary featuring wild tiger safaris, a dedicated butterfly conservatory, and forest hiking.",
        "address": "Bannerghatta Road, Bengaluru", "latitude": None, "longitude": None, "entry_fee": 350.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 8, "city": "Bengaluru", "state": "Karnataka",
        "name": "Nandi Hills Sunrise & Fortress Excursion",
        "category": "Nearby Excursion",
        "description": "Ancient hilltop fortress offering sweeping sunrise panoramas above mist-covered valleys, Tipu's Drop, and paragliding.",
        "address": "Chikkaballapur District, near Bengaluru", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 5.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 9. Bhopal (Madhya Pradesh, dest_id: 9)
    {
        "destination_id": 9, "city": "Bhopal", "state": "Madhya Pradesh",
        "name": "Shaukat Mahal & Sadar Manzil",
        "category": "Heritage",
        "description": "Unique architectural anomaly blending Indo-Islamic, Gothic, and Renaissance styles in the historic walled quarter.",
        "address": "Iqbal Maidan, Bhopal", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Late morning", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 9, "city": "Bhopal", "state": "Madhya Pradesh",
        "name": "TT Nagar Stadium & Sports Enclave",
        "category": "Sports & Recreation",
        "description": "Major athletic complex featuring synthetic athletic tracks, Olympic-sized swimming pools, and martial arts arenas.",
        "address": "TT Nagar, Bhopal", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 9, "city": "Bhopal", "state": "Madhya Pradesh",
        "name": "Van Vihar National Park Safari Trail",
        "category": "Adventure & Outdoors",
        "description": "Unique lakeside national park offering open-air cycling trails and natural animal habitats along Upper Lake.",
        "address": "Shyamla Hills, Bhopal", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 3.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 9, "city": "Bhopal", "state": "Madhya Pradesh",
        "name": "Sanchi Stupa UNESCO Heritage Excursion",
        "category": "Nearby Excursion",
        "description": "World-famous 3rd-century BCE Buddhist sanctuary commissioned by Emperor Ashoka, featuring magnificent torana gateways.",
        "address": "Sanchi, Raisen District", "latitude": None, "longitude": None, "entry_fee": 40.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 5.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 10. Brajrajnagar (Odisha, dest_id: 10)
    {
        "destination_id": 10, "city": "Brajrajnagar", "state": "Odisha",
        "name": "Rampur Forest Heritage Trail",
        "category": "Heritage",
        "description": "Historic riverfront route through ancient tribal woodland hamlets and colonial-era rail bridge viewpoints.",
        "address": "Rampur Colliery Road, Brajrajnagar", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 10, "city": "Brajrajnagar", "state": "Odisha",
        "name": "Brajrajnagar Sports Ground",
        "category": "Sports & Recreation",
        "description": "Regional recreation field and sports ground hosting community football leagues, athletics, and cultural meets.",
        "address": "Main Road, Brajrajnagar", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 10, "city": "Brajrajnagar", "state": "Odisha",
        "name": "Koilighugar Waterfall & Gorge Trail",
        "category": "Adventure & Outdoors",
        "description": "Spectacular 200-foot waterfall cascading through verdant sal forest with a submerged Shiva lingam shrine.",
        "address": "Kushmel, near Brajrajnagar", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 3.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 10, "city": "Brajrajnagar", "state": "Odisha",
        "name": "Hirakud Dam & Debrigarh Sanctuary Excursion",
        "category": "Nearby Excursion",
        "description": "One of the world's longest earthen dams accompanied by an eco-wildlife safari through Debrigarh Tiger Reserve.",
        "address": "Sambalpur & Bargarh Border, Odisha", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 6.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 11. Chandigarh (Chandigarh, dest_id: 11)
    {
        "destination_id": 11, "city": "Chandigarh", "state": "Chandigarh",
        "name": "Le Corbusier Capitol Complex",
        "category": "Heritage",
        "description": "UNESCO World Heritage modern architectural masterwork designed by Le Corbusier, featuring the iconic Open Hand monument.",
        "address": "Sector 1, Chandigarh", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 11, "city": "Chandigarh", "state": "Chandigarh",
        "name": "Chandigarh Golf Club & Sector 16 Stadium",
        "category": "Sports & Recreation",
        "description": "Championship 18-hole golf course and historic cricket stadium situated next to scenic Shivalik greenbelts.",
        "address": "Sector 6 & Sector 16, Chandigarh", "latitude": None, "longitude": None, "entry_fee": 200.0, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 11, "city": "Chandigarh", "state": "Chandigarh",
        "name": "Sukhna Wildlife Sanctuary Nepli Trail",
        "category": "Adventure & Outdoors",
        "description": "Protected forest reserve nestled in the lower Shivalik hills, offering peaceful nature trekking and sambar deer spotting.",
        "address": "North of Sukhna Lake, Chandigarh", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 3.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 11, "city": "Chandigarh", "state": "Chandigarh",
        "name": "Kasauli Pine Ridge Excursion",
        "category": "Nearby Excursion",
        "description": "Colonial hill station excursion featuring scenic pine forest walks, Gilbert Trail, and panoramic sunset viewpoints.",
        "address": "Kasauli, Himachal Pradesh (60 km)", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 6.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 12. Chennai (Tamil Nadu, dest_id: 12)
    {
        "destination_id": 12, "city": "Chennai", "state": "Tamil Nadu",
        "name": "Kapaleeshwarar Temple",
        "category": "Religious",
        "description": "7th-century Dravidian temple complex dedicated to Lord Shiva, featuring towering carved gopurams and sacred temple tanks.",
        "address": "Mylapore, Chennai", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 12, "city": "Chennai", "state": "Tamil Nadu",
        "name": "M.A. Chidambaram Stadium (Chepauk)",
        "category": "Sports & Recreation",
        "description": "India's second oldest cricket ground and legendary home of Chennai Super Kings, famed for its passionate cricket crowd.",
        "address": "Chepauk, Chennai", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 12, "city": "Chennai", "state": "Tamil Nadu",
        "name": "Guindy National Park & Deer Park Trail",
        "category": "Adventure & Outdoors",
        "description": "Rare protected national park situated within city limits, featuring dry evergreen scrub trails and spotted deer herds.",
        "address": "Guindy, Chennai", "latitude": None, "longitude": None, "entry_fee": 20.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 12, "city": "Chennai", "state": "Tamil Nadu",
        "name": "Mahabalipuram UNESCO Shore Temple Excursion",
        "category": "Nearby Excursion",
        "description": "7th-century coastal World Heritage monuments including monolithic rock-cut Rathas and the windswept Shore Temple.",
        "address": "Mahabalipuram, ECR Coast", "latitude": None, "longitude": None, "entry_fee": 40.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 6.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 13. Coimbatore (Tamil Nadu, dest_id: 13)
    {
        "destination_id": 13, "city": "Coimbatore", "state": "Tamil Nadu",
        "name": "Adiyogi Shiva & Dhyanalinga Complex",
        "category": "Monument",
        "description": "Guinness Record 112-foot steel statue of Adiyogi set against the majestic Western Ghats backdrop with meditation domes.",
        "address": "Velliangiri Foothills, Coimbatore", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Late afternoon", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 13, "city": "Coimbatore", "state": "Tamil Nadu",
        "name": "Nehru Stadium & Coimbatore Golf Club",
        "category": "Sports & Recreation",
        "description": "Premier athletic hub featuring state football grounds and a historic 18-hole championship golf course in Chettipalayam.",
        "address": "VOC Park Road, Coimbatore", "latitude": None, "longitude": None, "entry_fee": 150.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 13, "city": "Coimbatore", "state": "Tamil Nadu",
        "name": "Siruvani Waterfalls & Rainforest Trek",
        "category": "Adventure & Outdoors",
        "description": "Cascading forest waterfall celebrated for producing some of the world's tastiest mineral-rich natural spring water.",
        "address": "Siruvani Hills, near Coimbatore", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 3.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 13, "city": "Coimbatore", "state": "Tamil Nadu",
        "name": "Valparai Tea Plateaus & Anamalai Excursion",
        "category": "Nearby Excursion",
        "description": "Scenic Western Ghats mountain drive through 40 hairpin bends to mist-covered tea plantations and rainforest sanctuaries.",
        "address": "Valparai, Anamalai Hills", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 7.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 14. Delhi (Delhi, dest_id: 14)
    {
        "destination_id": 14, "city": "Delhi", "state": "Delhi",
        "name": "India Gate & Kartavya Path",
        "category": "Memorial",
        "description": "Iconic 42m stone archway memorial commemorating fallen soldiers, set along the grand ceremonial Kartavya Path.",
        "address": "Rajpath / Kartavya Path, New Delhi", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Sunset", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 14, "city": "Delhi", "state": "Delhi",
        "name": "Jawaharlal Nehru Stadium Complex",
        "category": "Sports & Recreation",
        "description": "Colossal multi-purpose sports arena and Olympic-standard athletic track hosting international matches and concerts.",
        "address": "Lodhi Road, New Delhi", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 14, "city": "Delhi", "state": "Delhi",
        "name": "Asola Bhatti Wildlife Sanctuary & Blue Lake Trail",
        "category": "Adventure & Outdoors",
        "description": "Lush southern Aravalli ridge sanctuary with picturesque blue waters, rugged cycling trails, and rare bird species.",
        "address": "Tughlakabad, South Delhi", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 3.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 14, "city": "Delhi", "state": "Delhi",
        "name": "Sultanpur National Bird Sanctuary Excursion",
        "category": "Nearby Excursion",
        "description": "Renowned Ramsar wetland paradise harboring over 250 species of resident and migratory birds from Siberia and Europe.",
        "address": "Gurugram-Jhajjar Highway, NCR", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 5.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 15. Ernakulam (Kerala, dest_id: 15)
    {
        "destination_id": 15, "city": "Ernakulam", "state": "Kerala",
        "name": "Mattancherry Dutch Palace",
        "category": "Palace",
        "description": "Historic palace gifted by the Portuguese featuring breathtaking murals depicting Hindu epics and royal palanquins.",
        "address": "Mattancherry, Ernakulam", "latitude": None, "longitude": None, "entry_fee": 10.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 15, "city": "Ernakulam", "state": "Kerala",
        "name": "Jawaharlal Nehru International Stadium Kaloor",
        "category": "Sports & Recreation",
        "description": "Massive 60,000-seater stadium celebrated for hosting Kerala Blasters football matches and international cricket.",
        "address": "Kaloor, Ernakulam", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 15, "city": "Ernakulam", "state": "Kerala",
        "name": "Mangalavanam Bird Sanctuary Mangrove Trail",
        "category": "Adventure & Outdoors",
        "description": "Ecologically sensitive coastal green lung of Kochi with tidal water canals and dense mangrove canopies.",
        "address": "Behind High Court, Ernakulam", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 15, "city": "Ernakulam", "state": "Kerala",
        "name": "Cherai Beach & Backwaters Day Excursion",
        "category": "Nearby Excursion",
        "description": "Scenic 15 km beach along the northern tip of Vypin Island where calm Arabian surf meets picturesque backwaters.",
        "address": "Vypin Island, Kochi", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 5.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 16. Gurugram (Haryana, dest_id: 16)
    {
        "destination_id": 16, "city": "Gurugram", "state": "Haryana",
        "name": "Heritage Transport Museum",
        "category": "Museum",
        "description": "Award-winning contemporary museum showcasing vintage cars, locomotives, aviation, and historic rural transport.",
        "address": "Tauru, near Gurugram", "latitude": None, "longitude": None, "entry_fee": 400.0, "currency": "INR",
        "best_time_to_visit": "Late morning", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 16, "city": "Gurugram", "state": "Haryana",
        "name": "DLF Golf and Country Club & Tau Devi Lal Stadium",
        "category": "Sports & Recreation",
        "description": "Gary Player-designed championship golf course with night floodlights and comprehensive athletic sporting track.",
        "address": "Sector 42 & Sector 38, Gurugram", "latitude": None, "longitude": None, "entry_fee": 500.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 16, "city": "Gurugram", "state": "Haryana",
        "name": "Damdama Lake Adventure Camp",
        "category": "Adventure & Outdoors",
        "description": "Natural rainwater lake surrounded by Aravalli ridges offering rock climbing, commando net crossings, and boating.",
        "address": "Sohna Road, Gurugram", "latitude": None, "longitude": None, "entry_fee": 200.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 16, "city": "Gurugram", "state": "Haryana",
        "name": "Neemrana Fort Palace Heritage Excursion",
        "category": "Nearby Excursion",
        "description": "Magnificent 15th-century tiered fortress built into the Aravalli hills, famed for vintage aerial zip-lining tours.",
        "address": "Neemrana, Delhi-Jaipur Highway (85 km)", "latitude": None, "longitude": None, "entry_fee": 500.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 6.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 17. Guwahati (Assam, dest_id: 17)
    {
        "destination_id": 17, "city": "Guwahati", "state": "Assam",
        "name": "Navagraha Nine Planets Temple",
        "category": "Heritage",
        "description": "Ancient astronomical and religious sanctuary dedicated to nine celestial bodies, perched atop Chitrachal Hill.",
        "address": "Chitrachal Hill, Guwahati", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 17, "city": "Guwahati", "state": "Assam",
        "name": "Indira Gandhi Athletic Stadium Sarusajai",
        "category": "Sports & Recreation",
        "description": "Assam's premier football and athletics stadium, home ground of NorthEast United FC with world-class tracks.",
        "address": "Sarusajai, Guwahati", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 17, "city": "Guwahati", "state": "Assam",
        "name": "Pobitora Wildlife Sanctuary Rhino Safari",
        "category": "Adventure & Outdoors",
        "description": "Wild grassland sanctuary holding the highest concentration of the endangered Indian one-horned rhinoceros.",
        "address": "Morigaon District, near Guwahati", "latitude": None, "longitude": None, "entry_fee": 250.0, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 4.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 17, "city": "Guwahati", "state": "Assam",
        "name": "Deepor Beel Ramsar Lake Excursion",
        "category": "Nearby Excursion",
        "description": "Vast natural freshwater wetland lake offering scenic boat excursions and birding amidst elephant corridor hills.",
        "address": "Kamrup District, southwest Guwahati", "latitude": None, "longitude": None, "entry_fee": 30.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 18. Hyderabad (Telangana, dest_id: 18)
    {
        "destination_id": 18, "city": "Hyderabad", "state": "Telangana",
        "name": "Chowmahalla Palace",
        "category": "Palace",
        "description": "Opulent palace of the Nizams of Hyderabad, boasting grand neoclassical courtyards and vintage royal carriages.",
        "address": "Khilwat, Old City, Hyderabad", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 18, "city": "Hyderabad", "state": "Telangana",
        "name": "Rajiv Gandhi International Cricket Stadium",
        "category": "Sports & Recreation",
        "description": "Iconic cricket stadium and home of Sunrisers Hyderabad with state-of-the-art sporting facilities in Uppal.",
        "address": "Uppal, Hyderabad", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 18, "city": "Hyderabad", "state": "Telangana",
        "name": "KBR National Park Nature Trail",
        "category": "Adventure & Outdoors",
        "description": "Rich biological sanctuary nestled in Jubilee Hills with natural rock formations, peacocks, and lush forest tracks.",
        "address": "Jubilee Hills, Hyderabad", "latitude": None, "longitude": None, "entry_fee": 30.0, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 18, "city": "Hyderabad", "state": "Telangana",
        "name": "Ananthagiri Hills & Nagasamudram Excursion",
        "category": "Nearby Excursion",
        "description": "Dense forest hill retreat near Vikarabad with ancient temple caves, trekking paths, and peaceful reservoir waters.",
        "address": "Vikarabad District (75 km)", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 6.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 19. Jaipur (Rajasthan, dest_id: 19)
    {
        "destination_id": 19, "city": "Jaipur", "state": "Rajasthan",
        "name": "Nahargarh Fort",
        "category": "Fort",
        "description": "Towering fort standing atop the rugged Aravalli ridge, offering sweeping sunset vistas over the entire Pink City.",
        "address": "Krishna Nagar, Brahampuri, Jaipur", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Sunset", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 19, "city": "Jaipur", "state": "Rajasthan",
        "name": "Sawai Mansingh Stadium & Polo Club",
        "category": "Sports & Recreation",
        "description": "Historic cricket stadium and royal polo club hosting national matches and international polo tournaments.",
        "address": "Amar Jawan Jyoti, Jaipur", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 19, "city": "Jaipur", "state": "Rajasthan",
        "name": "Jhalana Leopard Safari Reserve",
        "category": "Adventure & Outdoors",
        "description": "Premier open-jeep leopard safari tracking wild leopards in their natural scrubland territory amidst city hills.",
        "address": "Malviya Industrial Area, Jaipur", "latitude": None, "longitude": None, "entry_fee": 650.0, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 3.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 19, "city": "Jaipur", "state": "Rajasthan",
        "name": "Sambhar Salt Lake Desert Excursion",
        "category": "Nearby Excursion",
        "description": "India's largest inland saline lake stretching to the horizon, famous for train tracks, sunsets, and flamingo flocks.",
        "address": "Sambhar Lake, Rajasthan (80 km)", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 5.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 20. Jorapokhar (Jharkhand, dest_id: 20)
    {
        "destination_id": 20, "city": "Jorapokhar", "state": "Jharkhand",
        "name": "Panchet Dam & Garh Panchkot Foothills",
        "category": "Heritage",
        "description": "Ancient stone fortress ruins dating to the 5th century CE nestled at the base of Panchet Hill along Damodar waters.",
        "address": "Panchet, near Jorapokhar", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 20, "city": "Jorapokhar", "state": "Jharkhand",
        "name": "Digwadih Sports Stadium",
        "category": "Sports & Recreation",
        "description": "Historic sports pavilion and stadium hosting Ranji cricket fixtures and local athletic championships.",
        "address": "Digwadih, Dhanbad district", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 20, "city": "Jorapokhar", "state": "Jharkhand",
        "name": "Maithon Dam & Deer Park Island Cruise",
        "category": "Adventure & Outdoors",
        "description": "Expansive hydel reservoir with scenic speed-boat cruises to forested Sabon Pahari islands and deer conservation parks.",
        "address": "Maithon, Dhanbad", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 3.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 20, "city": "Jorapokhar", "state": "Jharkhand",
        "name": "Shikharji Mountain Wilderness Excursion",
        "category": "Nearby Excursion",
        "description": "Trek to the highest peak in Jharkhand at Parasnath Mountain, ascending through sacred groves and forested ridges.",
        "address": "Parasnath, Giridih District", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 6.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 21. Kochi (Kerala, dest_id: 21)
    {
        "destination_id": 21, "city": "Kochi", "state": "Kerala",
        "name": "Paradesi Synagogue & Jew Town",
        "category": "Heritage",
        "description": "Oldest active synagogue in the Commonwealth, featuring hand-painted blue Cantonese porcelain tiles and antique chandeliers.",
        "address": "Synagogue Lane, Jew Town, Kochi", "latitude": None, "longitude": None, "entry_fee": 10.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 21, "city": "Kochi", "state": "Kerala",
        "name": "Regional Sports Centre (RSC Kadavanthra)",
        "category": "Sports & Recreation",
        "description": "Kochi's premier indoor sports hub featuring Olympic swimming facilities, squash courts, and badminton arenas.",
        "address": "Kadavanthra, Kochi", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 21, "city": "Kochi", "state": "Kerala",
        "name": "Kumbalangi Eco Village Kayaking & Mangroves",
        "category": "Adventure & Outdoors",
        "description": "Pioneering eco-tourism backwater village where visitors kayak through mangrove trails and observe traditional fishing.",
        "address": "Kumbalangi, South Kochi", "latitude": None, "longitude": None, "entry_fee": 300.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 3.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 21, "city": "Kochi", "state": "Kerala",
        "name": "Athirappilly & Vazhachal Waterfalls Excursion",
        "category": "Nearby Excursion",
        "description": "Spectacular 80-foot wide waterfall cascading through Sholayar rainforest, famously termed the Niagara of South India.",
        "address": "Chalakudy, Thrissur District (65 km)", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 6.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 22. Kolkata (West Bengal, dest_id: 22)
    {
        "destination_id": 22, "city": "Kolkata", "state": "West Bengal",
        "name": "Dakshineswar Kali Temple & Belur Math",
        "category": "Religious",
        "description": "Iconic 19th-century Navaratna temple along the Hooghly River, connected by river ferry to Ramakrishna Mission headquarters.",
        "address": "Dakshineswar, Kolkata", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 22, "city": "Kolkata", "state": "West Bengal",
        "name": "Eden Gardens & Salt Lake Stadium",
        "category": "Sports & Recreation",
        "description": "Colosseum of Indian cricket and the monumental 85,000-seat Salt Lake Stadium, temple of Indian football.",
        "address": "BBD Bagh & Salt Lake, Kolkata", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 22, "city": "Kolkata", "state": "West Bengal",
        "name": "East Kolkata Wetlands Eco Nature Walk",
        "category": "Adventure & Outdoors",
        "description": "Ramsar wetland sanctuary and natural sewage-fed fish farming ecosystem offering birding and guided canal boat tours.",
        "address": "EM Bypass, Kolkata", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 3.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 22, "city": "Kolkata", "state": "West Bengal",
        "name": "Sundarbans Biosphere Tiger Safari Excursion",
        "category": "Nearby Excursion",
        "description": "The world's largest coastal mangrove forest and UNESCO World Heritage sanctuary, explored via river motorboats.",
        "address": "South 24 Parganas, West Bengal", "latitude": None, "longitude": None, "entry_fee": 500.0, "currency": "INR",
        "best_time_to_visit": "Early morning", "estimated_visit_hours": 8.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 23. Lucknow (Uttar Pradesh, dest_id: 23)
    {
        "destination_id": 23, "city": "Lucknow", "state": "Uttar Pradesh",
        "name": "The British Residency",
        "category": "Heritage",
        "description": "Historic compound of buildings that served as the refuge for British forces during the 1857 Siege of Lucknow.",
        "address": "Mahatma Gandhi Marg, Lucknow", "latitude": None, "longitude": None, "entry_fee": 25.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 23, "city": "Lucknow", "state": "Uttar Pradesh",
        "name": "Ekana International Cricket Stadium",
        "category": "Sports & Recreation",
        "description": "World-class 50,000-seat stadium and sports complex hosting IPL fixtures and international cricket tournaments.",
        "address": "Gomti Nagar Extension, Lucknow", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 23, "city": "Lucknow", "state": "Uttar Pradesh",
        "name": "Kukrail Reserve Forest & Gharial Sanctuary",
        "category": "Adventure & Outdoors",
        "description": "Lush deer park and endangered freshwater gharial rehabilitation center with shaded woodland walking paths.",
        "address": "Indira Nagar, Lucknow", "latitude": None, "longitude": None, "entry_fee": 30.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 23, "city": "Lucknow", "state": "Uttar Pradesh",
        "name": "Nawabganj Bird Sanctuary Excursion",
        "category": "Nearby Excursion",
        "description": "Serene wetland sanctuary along the Kanpur highway hosting thousands of migratory waterfowl and deer park trails.",
        "address": "Unnao District, near Lucknow (45 km)", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 24. Mumbai (Maharashtra, dest_id: 24)
    {
        "destination_id": 24, "city": "Mumbai", "state": "Maharashtra",
        "name": "Elephanta Caves",
        "category": "Heritage",
        "description": "UNESCO World Heritage rock-cut cave temples dating to the 5th century CE, featuring the iconic 20-foot Trimurti sculpture.",
        "address": "Gharapuri Island, Mumbai Harbour", "latitude": None, "longitude": None, "entry_fee": 40.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 24, "city": "Mumbai", "state": "Maharashtra",
        "name": "Wankhede Stadium & Brabourne Club",
        "category": "Sports & Recreation",
        "description": "World-famous seaside cricket stadium where India lifted the 2011 Cricket World Cup, set near Marine Drive.",
        "address": "Churchgate, Mumbai", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 24, "city": "Mumbai", "state": "Maharashtra",
        "name": "Sanjay Gandhi National Park & Kanheri Caves Trek",
        "category": "Adventure & Outdoors",
        "description": "Sprawling protected wilderness inside Mumbai featuring 109 rock-cut Buddhist caves, cycling trails, and leopard safari.",
        "address": "Borivali East, Mumbai", "latitude": None, "longitude": None, "entry_fee": 85.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 24, "city": "Mumbai", "state": "Maharashtra",
        "name": "Matheran Eco Hill Station Excursion",
        "category": "Nearby Excursion",
        "description": "Asia's only automobile-free hill retreat in the Western Ghats, celebrated for toy train journeys and cliff viewpoints.",
        "address": "Raigad District, near Mumbai (80 km)", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 7.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 25. Patna (Bihar, dest_id: 25)
    {
        "destination_id": 25, "city": "Patna", "state": "Bihar",
        "name": "Kumhrar Mauryan Archaeological Site",
        "category": "Heritage",
        "description": "Archaeological park preserving the monumental 80-pillared hall ruins of the ancient Mauryan capital Pataliputra.",
        "address": "Kumhrar, Patna", "latitude": None, "longitude": None, "entry_fee": 25.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 25, "city": "Patna", "state": "Bihar",
        "name": "Patliputra Sports Complex & Moin-ul-Haq Stadium",
        "category": "Sports & Recreation",
        "description": "State-of-the-art multi-discipline sports arena hosting Pro Kabaddi leagues, athletics, and regional cricket.",
        "address": "Kankarbagh & Rajendra Nagar, Patna", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 25, "city": "Patna", "state": "Bihar",
        "name": "Sanjay Gandhi Jaivik Udyan Eco Walk",
        "category": "Adventure & Outdoors",
        "description": "Sprawling botanical and zoological park with boating lake, rose garden, jungle trails, and rhinoceros conservation.",
        "address": "Bailey Road, Patna", "latitude": None, "longitude": None, "entry_fee": 30.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 3.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 25, "city": "Patna", "state": "Bihar",
        "name": "Nalanda University & Rajgir Hills Excursion",
        "category": "Nearby Excursion",
        "description": "UNESCO World Heritage 5th-century monastic university ruins coupled with Rajgir Vishwa Shanti Stupa aerial ropeway.",
        "address": "Nalanda & Rajgir, Bihar (90 km)", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 7.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 26. Shillong (Meghalaya, dest_id: 26)
    {
        "destination_id": 26, "city": "Shillong", "state": "Meghalaya",
        "name": "Shillong Peak & Viewpoint",
        "category": "Viewpoint",
        "description": "The highest altitude point in Meghalaya at 1,965m, offering majestic panoramic views of Shillong city and valleys.",
        "address": "Air Force Station, Laitkor Peak, Shillong", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 26, "city": "Shillong", "state": "Meghalaya",
        "name": "Jawaharlal Nehru Polo Ground Stadium",
        "category": "Sports & Recreation",
        "description": "Historic polo and football stadium nestled in pine valleys, the spiritual home of Shillong Lajong FC.",
        "address": "Polo Ground, Shillong", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 26, "city": "Shillong", "state": "Meghalaya",
        "name": "David Scott Trail & Mawphlang Sacred Forest",
        "category": "Adventure & Outdoors",
        "description": "Historic 16 km mountain bridle trek through cascading river valleys and ancient moss-covered Khasi sacred groves.",
        "address": "Mawphlang, East Khasi Hills", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 26, "city": "Shillong", "state": "Meghalaya",
        "name": "Cherrapunji (Sohra) & Living Root Bridge Excursion",
        "category": "Nearby Excursion",
        "description": "Day trip to the wettest plateau on earth, featuring Nohkalikai Falls, Mawsmai Cave, and bio-engineered living root bridges.",
        "address": "Sohra, Meghalaya (55 km)", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 7.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 27. Talcher (Odisha, dest_id: 27)
    {
        "destination_id": 27, "city": "Talcher", "state": "Odisha",
        "name": "Bhimkund Rock-Cut Sleeping Vishnu",
        "category": "Heritage",
        "description": "Gigantic 8th-century open-air rock-cut monolith of Lord Vishnu reclining on Ananta Shesha in the Brahmani riverbed.",
        "address": "Bhimkund, Talcher", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 27, "city": "Talcher", "state": "Odisha",
        "name": "Talcher Recreation Club & Sports Ground",
        "category": "Sports & Recreation",
        "description": "Town community sports enclave featuring cricket grounds, volleyball arenas, and athletic recreation spaces.",
        "address": "Colliery Colony, Talcher", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 27, "city": "Talcher", "state": "Odisha",
        "name": "Tikarpada Gorge & Gharial Sanctuary",
        "category": "Adventure & Outdoors",
        "description": "Breathtaking 22 km river gorge cutting through dense Eastern Ghats forests, with boat safaris and freshwater crocs.",
        "address": "Mahanadi Gorge, Angul District", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 27, "city": "Talcher", "state": "Odisha",
        "name": "Satkosia Tiger Reserve Wilderness Excursion",
        "category": "Nearby Excursion",
        "description": "Pristine tiger reserve with river canyon eco-camps, canopy birdwatching walks, and night stargazing.",
        "address": "Satkosia Gorge Sanctuary, Angul", "latitude": None, "longitude": None, "entry_fee": 200.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 6.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 28. Thiruvananthapuram (Kerala, dest_id: 28)
    {
        "destination_id": 28, "city": "Thiruvananthapuram", "state": "Kerala",
        "name": "Kuthiramalika Palace Museum",
        "category": "Palace",
        "description": "Exquisite Travancore wooden palace featuring 122 carved wooden horses, ivory carvings, and royal heirlooms.",
        "address": "East Fort, Thiruvananthapuram", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 28, "city": "Thiruvananthapuram", "state": "Kerala",
        "name": "Greenfield International Stadium",
        "category": "Sports & Recreation",
        "description": "India's first DBOT model international multi-sports complex and football/cricket stadium with modern athletic tracks.",
        "address": "Kariavattom, Thiruvananthapuram", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Evening", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 28, "city": "Thiruvananthapuram", "state": "Kerala",
        "name": "Neyyar Dam Wildlife Safari & Lion Park",
        "category": "Adventure & Outdoors",
        "description": "Lakeside wildlife sanctuary nestled at the foot of Agasthyamalai hills, offering lion safari park buses and reservoir boating.",
        "address": "Neyyar Dam, 30 km from city", "latitude": None, "longitude": None, "entry_fee": 250.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 3.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 28, "city": "Thiruvananthapuram", "state": "Kerala",
        "name": "Varkala Cliff & Papanasam Beach Excursion",
        "category": "Nearby Excursion",
        "description": "Dramatic red laterite coastal cliffs plunging into the Arabian Sea, famous for coastal cafes, paragliding, and holy springs.",
        "address": "Varkala, 45 km north", "latitude": None, "longitude": None, "entry_fee": None, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 5.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },

    # 29. Visakhapatnam (Andhra Pradesh, dest_id: 29)
    {
        "destination_id": 29, "city": "Visakhapatnam", "state": "Andhra Pradesh",
        "name": "Thotlakonda Ancient Buddhist Monastery",
        "category": "Heritage",
        "description": "2,000-year-old Hinayana Buddhist monastic ruins situated atop a hill overlooking the Bay of Bengal coastline.",
        "address": "Bheemunipatnam Road, Visakhapatnam", "latitude": None, "longitude": None, "entry_fee": 20.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 2.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 29, "city": "Visakhapatnam", "state": "Andhra Pradesh",
        "name": "Dr. YSR ACA-VDCA Cricket Stadium",
        "category": "Sports & Recreation",
        "description": "Picturesque international cricket stadium framed by emerald mountain ridges, host to major IPL and ODI matches.",
        "address": "PM Palem, Visakhapatnam", "latitude": None, "longitude": None, "entry_fee": 100.0, "currency": "INR",
        "best_time_to_visit": "Afternoon", "estimated_visit_hours": 1.5,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 29, "city": "Visakhapatnam", "state": "Andhra Pradesh",
        "name": "Katiki Waterfalls & Ananthagiri Jungle Trek",
        "category": "Adventure & Outdoors",
        "description": "Thrilling 50-foot natural waterfall fed by the Gosthani River, reached via scenic rocky trails and bamboo groves.",
        "address": "Katiki, near Borra Caves", "latitude": None, "longitude": None, "entry_fee": 50.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 4.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    },
    {
        "destination_id": 29, "city": "Visakhapatnam", "state": "Andhra Pradesh",
        "name": "Araku Valley & Borra Caves Excursion",
        "category": "Nearby Excursion",
        "description": "Million-year-old subterranean stalactite limestone caves coupled with an enchanting coffee plantation valley retreat.",
        "address": "Araku Valley, Eastern Ghats (115 km)", "latitude": None, "longitude": None, "entry_fee": 80.0, "currency": "INR",
        "best_time_to_visit": "Morning", "estimated_visit_hours": 8.0,
        "source": "AirCast Curated Travel Dataset", "source_url": None, "is_active": True
    }
]

def main():
    with DATA_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)

    existing_names = {p["name"].strip().casefold() for p in data["places"]}
    added = 0
    for place in ENRICHED_ADDITIONS:
        if place["name"].strip().casefold() not in existing_names:
            data["places"].append(place)
            existing_names.add(place["name"].strip().casefold())
            added += 1

    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Successfully enriched places_data.json: added {added} new attractions across all cities.")
    print(f"Total places in places_data.json: {len(data['places'])}")

if __name__ == "__main__":
    main()
