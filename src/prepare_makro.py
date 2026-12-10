"""Add the columns DataBUS needs to data/original/CZ_makro_short.csv and write data/CZ_makro_long.csv.

Added columns:
  * `taxon`: `Vysledky_Taxon`, with the Czech names in TAXON_MAP translated,
  * `element`: the Czech element code (Vysledky_makrozbTyp) as a Neotoma element name,
  * `value` and `units`: the count (sumaCele) or weight (sumaHmot) of the row, with its unit,
  * `collector`, `datasetpi`, `sampleanalyst`: contacts as "Family, I." ("Roleček J., BÚ AVČR Brno"
    -> "Roleček, J.").

Run (from the repo root):
    uv run src/prepare_makro.py
"""

import code
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "original" / "Makro_CZSK_Export_whole.csv"
LONG = ROOT / "data" / "Makro_CZSK_Export_whole_mod.csv"


# CONFIRM: the file does not state the units of sumaCele / sumaHmot; these are the working assumptions.
COUNT_UNIT = "NISP"
WEIGHT_UNIT = "grams"

# Raw role column -> new template column. CONFIRM: the file does not say which role each person has.
#   archVed (excavation lead) -> collector;  Botanik (botanist) -> dataset PI and sample analyst.
CONTACT_COLUMNS = {"collector": "archVed", "datasetpi": "Botanik", "sampleanalyst": "Botanik"}

ADDED_COLUMNS = ["country", "taxon", "element", "value", "units", "geochrontype", "age_type"] + list(CONTACT_COLUMNS)

# Country codes are changed to coutry names
COUNTRY_MAP = {
    "CZ": "Czech Republic",
    "SK": "Slovakia",
    "PL": "Poland",
}

# Czech taxon names (Vysledky_Taxon) -> Neotoma ndb.taxa.taxonname. Every other name is used as written.
TAXON_MAP = {
    "Abies/Picea": "Picea/Abies",
    "Acer cf.# campestre": "Acer cf. A. campestre",
    "Acer cf.# platanoides": "Acer cf. A. platanoides",
    "Acer spec.": "Acer sp.",
    "Achillea millefolium": "Achillea millefolium agg.",
    "Acinos": "Clinopodium",
    "Acinos arvensis": "Clinopodium acinos",
    "Agrostis spec.": "Agrostis sp.",
    "Ajuga genevensis/reptans": "Ajuga genevensis/A. reptans",
    "Alchemilla spec.#": "Alchemilla group",
    "Alchemilla vulgaris agg.": "Alchemilla sp.",
    "Alisma cf.# plantago-aquatica": "Alisma cf. A. plantago-aquatica",
    "Alnus cf.# glutinosa": "Alnus cf. A. glutinosa",
    "Alnus glutinosa/incana": "Alnus glutinosa/A. incana",
    "Alnus glutinosa/incana#": "Alnus glutinosa/A. incana",
    "Alnus sp./Betula sp.": "Betula/Alnus",
    "Alnus spec.#": "Alnus sp.",
    "Amaranthus#": "Amaranthus sp.",
    "Amblystegium kochii": "Hygroamblystegium humile",
    "Amblystegium sp.": "Amblystegium/Hygroamblystegium",
    "Anomodon attenuatus": "Pseudanomodon attenuatus",
    "Anthoxanthum odoratum agg.": "Anthoxanthum sp.",
    "Arctium minus s.l.": "Arctium cf. A. minus",
    "Artemisia spec.": "Artemisia sp.",
    "Atriplex nitens": "Atriplex sagittata",
    "Atriplex spec.#": "Atriplex sp.",
    "Barbula sp.= Didymodon tophaceus": "Didymodon tophaceus",
    "Batrachium sp.": "Ranunculus sect. Batrachium",
    "Batrachium species": "Ranunculus sect. Batrachium",
    "Betula cf.# pendula": "Betula cf. B. pendula",
    "Betula humilis/nana": "Betula humilis/B. nana",
    "Betula pendula/pubescens": "Betula pendula/B. pubescens",
    "Betula pendula/pubescens (alba-Typ)": "Betula pendula/B. pubescens",
    "Betula#": "Betula sp.",
    "Bidens tripartita ssp. bullata": "Bidens tripartita",
    "Brachythecium velutinum": "Brachytheciastrum velutinum",
    "Bromus spec.": "Bromus sp.",
    "Bryozooa": "Bryozoa",
    "Bryum pseudotriquetrum": "Ptychostomum pseudotriquetrum",
    "Calliergon sarmentosum": "Warnstorfia exannulata",
    "Campanula spec.": "Campanula sp.",
    "Camptothecium lutescens": "Homalothecium lutescens",
    "Campylium elodes": "Campyliadelphus elodes",
    "Campylium polygamum": "Drepanocladus polygamus",
    "Carduus spec.": "Carduus sp.",
    "Carex acuta/fusca": "Carex acuta/C. nigra",
    "Carex acutiformis/flacca": "Carex acutiformis/C. flacca",
    "Carex appropinquata/paniculata": "Carex appropinquata/C. paniculata",
    "Carex elata/gracilis": "Carex elata/C. gracilis",
    "Carex flacca/flava": "Carex flacca/C. flava",
    "Carex flacca/rostrata/hostiana": "Carex flacca/C. rostrata/C. hostiana",
    "Carex flava aggr.": "Carex flava agg.",
    "Carex flava/pendula": "Carex flava/C. pendula",
    "Carex hartmanii": "Carex hartmaniorum",
    "Carex nigra/parviflora": "Carex nigra/C. parviflora",
    "Carex ovalis": "Carex leporina",
    "Carex riparia/vesicaria": "Carex riparia/C. vesicaria",
    "Carex rostrata/vesicaria": "Carex rostrata/C. vesicaria",
    "Carex sect. phycocystis": "Carex sp.",
    "Carex sect. vulpinae": "Carex otrubae/C. vulpina",
    "Carex serotina": "Carex oederi",
    "Carex sp. (2D) - bicarpelátní": "Carex (2-carpellate)",
    "Carex sp. (3D) - tricarpelátní": "Carex (3-carpellate)",
    "Carex spec.": "Carex sp.",
    "Carex spec. bicarpellat": "Carex (2-carpellate)",
    "Carex spec. tricarpellat": "Carex (3-carpellate)",
    "Carex sylvatica/pseudocyperus": "Carex sylvatica/C. pseudocyperus",
    "Carex typ acutiformis/flacca/flava agg.": "Carex sp.",
    "Carex viridula": "Carex oederi",
    "Carex viridula (serotina)": "Carex oederi",
    "cf.# Sorbus spec.": "cf. Sorbus sp.",
    "Chara spec.": "Chara sp.",
    "Chenopodium glaucum/rubrum": "Chenopodium glaucum/C. rubrum",
    "Chenopodium spec.": "Chenopodium sp.",
    "Cirsium arvense/palustre": "Cirsium arvense/C. palustre",
    "Cirsium cf.# arvense": "Cirsium cf. C. arvense",
    "Cirsium spec.": "Cirsium sp.",
    "Coenococcum geophilum": "Cenococcum geophilum",
    "Cornus cf.# sanguinea": "Cornus cf. C. sanguinea",
    "Corylus#": "Corylus sp.",
    "Crataegus spec.": "Crataegus sp.",
    "Cratoneuron commutatum": "Palustriella commutata",
    "Cratoneuron decipiens": "Palustriella decipiens",
    "Cratoneurum commutatum": "Palustriella commutata",
    "Cuscuta spec.": "Cuscuta sp.",
    "Dianthus carthusianorum s.str.": "Dianthus carthusianorum",
    "Dianthus spec.": "Dianthus sp.",
    "Dicranella palustris": "Diobelonella palustris",
    "Drepanocladus cossonii": "Scorpidium cossonii",
    "Drepanocladus exannulatus": "Warnstorfia exannulata",
    "Drepanocladus exannulatus/fluitans": "Warnstorfia exannulata/W. fluitans",
    "Drepanocladus fluitans": "Warnstorfia fluitans",
    "Drepanocladus intermedius": "Scorpidium cossonii/S. revolvens",
    "Drepanocladus revolvens s. str.": "Scorpidium revolvens",
    "Drepanocladus vernicosus": "Hamatocaulis vernicosus",
    "dřevo": "Spermatophyta (arboreal)",
    "Eleocharis ovata/uniglumis": "Eleocharis ovata/E. uniglumis",
    "Epilobium parviflorum/hirsutum": "Epilobium parviflorum/E. hirsutum",
    "Eurhynchium": "Eurhynchium sp.",
    "Eurhynchium hians": "Oxyrrhynchium hians",
    "Fragaria cf.# vesca": "Fragaria cf. F. vesca",
    "Fragaria spec.": "Fragaria sp.",
    "Fragaria/Potentilla": "Potentilla/Fragaria",
    "Fraxinus spec.": "Fraxinus sp.",
    "Fumaria officinalis s.l.": "Fumaria officinalis",
    "Fumaria officinalis#": "Fumaria officinalis",
    "Galeopsis bifida/tetrahita": "Galeopsis bifida/G. tetrahit",
    "Galeopsis spec.": "Galeopsis sp.",
    "Galeopsis speciosa#": "Galeopsis speciosa",
    "Galium cf.# aparine": "Galium cf. G. aparine",
    "Galium spec.": "Galium sp.",
    "Glechoma hederacea s.l.": "Glechoma hederacea agg.",
    "Glyceria spec.": "Glyceria sp.",
    "Hieracium spec.": "Hieracium sp.",
    "Homalothecium nitens": "Tomentypnum nitens",
    "Hordeum vulgare mehrz.": "Hordeum vulgare",
    "Hypericum perforatum s.str.": "Hypericum perforatum",
    "Hypericum spec.": "Hypericum sp.",
    "Hypnum lindbergii": "Calliergonella lindbergii",
    "jehličnan indet.": "Coniferae",
    "Juncus conglomeratus/effusus": "Juncus effusus/J. conglomeratus",
    "Juncus spec.": "Juncus sp.",
    "Lamium spec.": "Lamium sp.",
    "Lemna minor/gibba": "Lemna minor/L. gibba",
    "Lemna spec.": "Lemna sp.",
    "Leontodon spec.": "Leontodon sp.",
    "Leskeella nervosa": "Pseudoleskeella nervosa",
    "Linum spec.": "Linum sp.",
    "listnáč indet.": "Angiospermae undiff. (hardwood trees)",
    "listnáč indet.": "Angiospermae undiff. (hardwood trees) ",
    "Lotus corniculatus s. str.": "Lotus corniculatus",
    "Lotus corniculatus/uliginosus": "Lotus corniculatus/L. pedunculatus",
    "Luzula spec.": "Luzula sp.",
    "Lycopus europaeus/exaltatus": "Lycopus europaeus/L. exaltatus",
    "Lycopus europaeus/exaltaus": "Lycopus europaeus/L. exaltatus",
    "Lysimachia spec.": "Lysimachia sp.",
    "Melissa": "Melissa sp.",
    "Mentha aquatica/arvensis": "Mentha aquatica/M. arvensis",
    "Mentha arvensis/aquatica": "Mentha aquatica/M. arvensis",
    "Mentha spec.": "Mentha sp.",
    "Mnium undulatum": "Plagiomnium undulatum",
    "Molinia caerulea ssp. arundinacea": "Molinia arundinacea",
    "Mylia annomala": "Mylia anomala",
    "Myosotis spec.": "Myosotis sp.",
    "Neckera complanata": "Alleniella complanata",
    "Odontites verna ssp. serotina": "Odontites vernus subsp. serotinus",
    "Oenanthe/Cicuta": "Cicuta/Oenanthe",
    "Oxycoccus": "Vaccinium sect. Oxycoccus",
    "Papaver dubium/rhoeas": "Papaver dubium/P. rhoeas",
    "Papaver spec.": "Papaver sp.",
    "Persicaria lapathifolia agg.": "Persicaria lapathifolia sensu lato",
    "Persicaria lapathifolia s.str.": "Persicaria lapathifolia",
    "Phleum pratense s.str.": "Phleum pratense",
    "Picea/Larix": "Larix/Picea",
    "Picea/Pinus": "Pinus/Picea",
    "Picris hieracioides s.l.": "Picris hieracioides",
    "Pinus cf.# sylvestris": "Pinus cf. P. sylvestris",
    "Pinus spec.": "Pinus sp.",
    "Plantago lanceolata/maritima": "Plantago lanceolata/P. maritima",
    "Plantago major s.l.": "Plantago major sensu lato",
    "Poa palustris#": "Poa palustris",
    "Polygonum aviculare agg.": "Polygonum aviculare group",
    "Polygonum convolvulus/aviculare": "Polygonum convolvulus/P. aviculare",
    "Polygonum hydropiper/mite": "Persicaria hydropiper/P. mitis",
    "Polygonum hydropiper#": "Persicaria hydropiper",
    "Polygonum lapathifolium agg.": "Persicaria lapathifolia sensu lato",
    "Polygonum lapathifolium s.str.#": "Persicaria lapathifolia",
    "Polygonum mite#": "Persicaria mitis",
    "Polygonum spec.": "Polygonum sp.",
    "Polygonum/Pesicaria": "Bistorta/Persicaria/Polygonum",
    "Populus spec.": "Populus sp.",
    "Portulaca oleracea s.l.": "Portulaca oleracea",
    "Potamogeton crispus/natans": "Potamogeton crispus/P. natans",
    "Potamogeton plantagineus": "Potamogeton coloratus",
    "Potamogeton spec.": "Potamogeton sp.",
    "Potentilla spec.": "Potentilla sp.",
    "Primula elatior/veris": "Primula elatior/P. veris",
    "Prunella cf.# vulgaris": "Prunella cf. P. vulgaris",
    "Prunella vulgaris/laciniata": "Prunella vulgaris/P. laciniata",
    "Prunus spec.!": "Prunus sp.",
    "Quercus spec.": "Quercus sp.",
    "Ranunculus acris/repens": "Ranunculus acris/R. repens",
    "Ranunculus aquatilis agg.#": "Ranunculus aquatilis group",
    "Ranunculus auricomus aggr.": "Ranunculus auricomus agg.",
    "Ranunculus repens/bulbosus": "Ranunculus repens/R. bulbosus",
    "Ranunculus spec.#": "Ranunculus sp.",
    "Ranunculus subgen. Ranunculus": "Ranunculus subg. Ranunculus",
    "Rhinanthus#": "Rhinanthus sp.",
    "Rosa spec.": "Rosa sp.",
    "Rubus caesius/fruticosus": "Rubus caesius/R. fruticosus",
    "Rubus fruticosus aggr.": "Rubus fruticosus agg.",
    "Rubus fruticosus/idaeus": "Rubus fruticosus/R. idaeus",
    "Rubus spec.": "Rubus sp.",
    "Rumex acetosa/arifolius": "Rumex acetosa/R. arifolius",
    "Rumex acetosella agg.": "Rumex acetosella sensu lato",
    "Rumex obtusifolius s.l.": "Rumex obtusifolius sensu lato",
    "Rumex spec.": "Rumex sp.",
    "Salix spec.": "Salix sp.",
    "Sambucus nigra/racemosa": "Sambucus nigra/S. racemosa",
    "Sambucus spec.": "Sambucus sp.",
    "Schoenoplectus spec.": "Schoenoplectus sp.",
    "Scirpus cespitosus": "Trichophorum cespitosum",
    "Scirpus cf.# lacustris": "Scirpus cf. S. lacustris",
    "Scirpus hudsonianus": "Trichophorum pumilum",
    "Scirpus mucronatus": "Schoenoplectus mucronatus",
    "Scirpus pumilus": "Trichophorum pumilum",
    "Scirpus spec.": "Scirpus sp.",
    "Scirpus triqueter": "Schoenoplectus triqueter",
    "Scleranthus annuus s.str.": "Scleranthus annuus",
    "Scleropodium purum": "Pseudoscleropodium purum",
    "Scorpidium scorpidoides": "Scorpidium scorpidoides",
    "Silene spec.": "Silene sp.",
    "Solanum luteum": "Solanum villosum",
    "Solanum spec.": "Solanum sp.",
    "Sonchus spec.": "Sonchus sp.",
    "Sparganium erectum s.l.": "Sparganium erectum",
    "Sparganium erectum s.str.": "Sparganium erectum subsp. erectum",
    "Sparganium erectum s.str.#": "Sparganium erectum subsp. erectum",
    "Sparganium erectum ssp. microcarpum": "Sparganium erectum subsp. microcarpum",
    "Sphagnum magellanicum agg.": "Sphagnum divinum/S.medium",
    "Sphagnum medium/divinum": "Sphagnum divinum/S. medium",
    "Sphagnum nemoreum": "Sphagnum capillifolium",
    "Sphagnum recurvum agg": "Sphagnum recurvum agg.",
    "Sphagnum spec.": "Sphagnum sp.",
    "Stachys spec.": "Stachys sp.",
    "Stellaria graminea/palustris": "Stellaria graminea/S. palustris",
    "Stellaria graminea/uliginosa": "Stellaria graminea/S. alsine",
    "Stellaria media#": "Stellaria media",
    "Stellaria spec.": "Stellaria sp.",
    "Taraxacum cf.# officinale agg.": "Taraxacum sp.",
    "Taraxacum officinale aggr.": "Taraxacum officinale group",
    "Taraxacum spec.": "Taraxacum sp.",
    "Taxiphyllum depressum": "Taxiphyllum wissgrillii",
    "Thalictrum spec.": "Thalictrum sp.",
    "Thuidium philibertii": "Thuidium assimile",
    "Tilia spec.": "Tilia sp.",
    "Trifolium campestre/dubium": "Trifolium campestre/T. dubium",
    "Trifolium pratense s.l.": "Trifolium pratense",
    "Trifolium repens s. str.#": "Trifolium repens",
    "Trifolium spec.": "Trifolium sp.",
    "Triglochin maritimum": "Triglochin maritima",
    "Triticum aestivum s.str.": "Triticum aestivum",
    "Typha angustifolia/latifolia": "Typha latifolia/T. angustifolia",
    "Typha latifolia/angustifolia": "Typha latifolia/T. angustifolia",
    "Typha spec.": "Typha sp.",
    "Ulmus spec.": "Ulmus sp.",
    "Urtica spec.#": "Urtica sp.",
    "Vaccinium cf.# myrtillus": "Vaccinium cf. V. myrtillus",
    "Vaccinium uliginosum (agg.)": "Vaccinium uliginosum",
    "Vaccinium uliginosum aggr.": "Vaccinium uliginosum",
    "Valeriana dioica#": "Valeriana dioica",
    "Valeriana officinalis#": "Valeriana officinalis",
    "Valeriana spec.": "Valeriana sp.",
    "Valerianella spec.": "Valerianella sp.",
    "Veronica beccabunga/anagallis-aquatica": "Veronica anagallis-aquatica/V. beccabunga",
    "Veronica hederifolia s. l.": "Veronica hederifolia agg.",
    "Veronica opaca#": "Veronica opaca",
    "Veronica spec.": "Veronica sp.",
    "Viola arvensis/tricolor": "Viola arvensis/V. tricolor",
    "Viola arvensis#": "Viola arvensis",
    "Viola canina s.str.": "Viola canina",
    "Viola reichenbachiana/riviana#": "Viola reichenbachiana/V. riviniana",
    "Viola reichenbachiana#": "Viola reichenbachiana",
    "Viola spec.": "Viola sp.",
    
}

# Czech element code (Vysledky_makrozbTyp) -> Neotoma ndb.variableelements.variableelement.
# se/plod ("seed/fruit") -> "seed": that is the element Neotoma's existing plant-macrofossil variables
# Ask Petr to check translations.
ELEMENT_MAP = {
    "bPluchy": "lemma base",
    "brachyblast": "short-shoot",
    "číška": "cupula",
    "diafragma": "diaphragm",
    "dř_kmen": "log",
    "dř_kořen": "root",
    "dř_větev": "branch",
    "dř_větv": "twig",
    "drevo": "wood",
    "epid": "epidermis",
    "f_sis": "megastrobilus",
    "f_šiš": "megastrobilus",
    "f-šiš": "megastrobilus",
    "houba": "hyphae",
    "jehlice": "needle",
    "jehněda": "catkin",
    "jiné": "unspecified",
    "jizva": "leaf scar",
    "klásek": "spikelet",
    "kolonie": "colony",
    "kořen": "root",
    "kosti": "bone",
    "kůra": "bark",
    "kvě_ství": "inflorescence",
    "květ": "flower",
    "listen": "bract",
    "m_šiš": "microstrobilus",
    "m_šiška": "microstrobilus",
    "megaspo": "megaspore",
    "mošnička": "perigynium",
    "nezn": "unspecified",
    "nod": "node",
    "obilka": "caryopsis",
    "odden": "rhizome",
    "oddenek": "rhizome",
    "oog": "oogonia",
    "oogonium": "oogonia",
    "oosp": "oospore",
    "oospora": "oospore",
    "oospores": "oospore",
    "oplodí": "pericarp",
    "oříšek": "nut",
    "peridermis": "periderm",
    "pletivo": "tissue",
    "pleva": "glume",
    "plo_ství": "infructescence",
    "plod": "fruit",
    "pupen": "bud",
    "řasa": "unspecified",
    "rhizom": "rhizome",
    "rostlina": "plant",
    "scarces": "leaf scar",
    "schránky": "test",
    "semeno": "seed",
    "šiška": "cone",
    "sklerocia": "sclerotium",
    "sklerocium": "sclerotium",
    "spindles": "spindle",
    "stéblo": "culm",
    "spor": "sporangium",
    "stat": "statoblast",
    "stéblo": "culm",
    "trn": "thorn",
    "tyč": "stamen",
    "uhlíky": "charcoal",
    "víčko": "operculum",
    "vřeteno": "spindle",
    "se/plod": "fruit/seed",
    "mech": "stem, leaf",
    "veget": "vegetative",
    "dřevo": "wood",
    "list": "leaf",
    "tobolka": "capsule",
    "periderm": "periderm",
    "šupina": "catkin scale",
    "spindl": "spindle",
    "uhlík": "charcoal",
    "křídlo": "wing",
    "větvička": "twig",
}

# Original element code -> (replacement taxon, replacement element).
# These overrides take precedence over TAXON_MAP and ELEMENT_MAP.
ELEMENT_TAXON_OVERRIDES = {
    "ršup": ("Osteichthyes undiff.", "scale"),
    "rzub": ("Osteichthyes undiff.", "tooth"),
    "ryby": ("Osteichthyes undiff.", "tooth"),
    "ostr": ("Ostracoda", "unspecified"),
    "měkk": ("Mollusca", "valve"),
    "hmyz": ("Insecta indet.", "unspecified"),
    "clad": ("Cladocera undiff.", "unspecified"),
    "Clad": ("Cladocera undiff.", "unspecified"),

    # Add further rules using the same structure:
    # "original_code": ("replacement taxon", "replacement element"),
}

# Czech dating method (metoda) -> Neotoma ndb.geochrontypes.geochrontype.
# Methods not listed here (for example "jiné", the depth-age model values) give a blank cell.
METODA_MAP = {
    "C14 datace": "Carbon-14",
    "14C datace": "Carbon-14",
}

AGE_TYPE_MAP = {
    "C14 datace": "Radiocarbon years BP",
    "14C datace": "Radiocarbon years BP",
}

# Original taxon (Vysledky_Taxon) -> (replacement taxon, replacement element).
# Applied after ELEMENT_TAXON_OVERRIDES, so it wins when both rules match.
# Use None as the element to keep the element already assigned to the row.
TAXON_OVERRIDES = {
    "brouci (krovky)": ("Coleoptera", "wing"),
    "chrostíci": ("Trichoptera", "larval case"),
    "mravenec (hlava)": ("Formicidae", "carapax"),

}

def _number(text):
    """Return a float from a CSV cell, or None when it is blank."""
    text = text.strip()
    return round(float(text), 6) if text else None


def _text(value):
    """CSV text for a number: 50.0 -> "50", 0.25 -> "0.25"."""
    return str(int(value)) if float(value).is_integer() else str(value)

CONTACT_MAP = {
    "Chaloupková": "Chaloupková, K.",
    "Dohnal, Mejstřík": "Dohnal, Z.|Mejstřík, V.",
    "Hájková, Ústav botaniky a zoologie PřF MU, Brno": "Hájková, P.",
    "Jankovská": "Jankovská, V.",
    "Novák Jan": "Novák, J.",
    "Petr Pokorný, CTS": "Pokorný, P.",
    "Petra Hájková, Ústav botaniky a zoologie PřF MU, Brno": "Hájková, P.",
    "Novák Jan, PřF UK Praha": "Novák, J.",
    "Petřík Jan, Masarykova univerzita, Brno": "Petřík, J.",
    "Pišút Peter, Katedra fyzickej geografie a geoinformatiky, Univerzita Komenského v Bratislavě": "Pišút, P.",
    "Péter Tóth": "Tóth, P.",
    "Stachowicz-Rybka Renata, W. Szafer Institute of Botany, Polish Academy of Sciences": "Stachowicz-Rybka, R.",
    "Treml V. PrF UK": "Treml, V.",
    "Šolcová A. (Potůčková)": "Šolcová, A.",
    "Šolcová A. (Potůčková), Katedra botaniky, PřF UK, Praha": "Šolcová, A.",
}

def format_contact(text):
    """Resolve manual overrides first, then format contacts automatically."""
    """Write contacts the way nh.get_contacts matches them: "Family, I." ("Roleček J., BÚ AVČR Brno").

     Returns "" for a cell that cannot be read (no initials found); the caller reports it. Several
     people separated by ";" are joined with "|", which DataBUS splits back into separate contacts.
     """
    text = (text or "").strip()

    if not text:
        return ""

    # Override the entire cell, including unusual multi-person entries.
    if text in CONTACT_MAP:
        return CONTACT_MAP[text]

    people = []

    for person in text.split(";"):
        person = person.strip()

        if not person:
            continue

        # Override an individual person within a multi-person cell.
        if person in CONTACT_MAP:
            mapped = CONTACT_MAP[person]

            if not mapped:
                return ""

            people.append(mapped)
            continue

        # Automatic fallback: remove affiliation and extract initials.
        words = person.split(",")[0].split()
        initials = []

        while (
            words
            and len(words[-1]) == 2
            and words[-1][0].isupper()
            and words[-1][1] == "."
        ):
            initials.insert(0, words.pop())

        if not (words and initials):
            return ""

        people.append(f"{' '.join(words)}, {''.join(initials)}")

    return "|".join(people)


def read_raw():
    # utf-8-sig drops the BOM that the raw file starts with (the first header would otherwise be
    # "﻿Vyzkumy_Vyzkum").
    with open(RAW, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def add_columns(rows):
    """Return the rows with the added columns, and the contacts that could not be read."""
    unreadable = set()
    out_rows = []

    for row in rows:
        out = dict(row)
        # A row carries either a count (sumaCele) or a weight (sumaHmot), never both in this file.
        # A row with neither gets a blank value, which DataBUS skips.
        count, weight = _number(row["sumaCele"]), _number(row["sumaHmot"])
        if count is not None:
            value, units = count, COUNT_UNIT
        elif weight is not None:
            value, units = weight, WEIGHT_UNIT
        else:
            value, units = None, ""
        
        raw_taxon = row["Vysledky_Taxon"]
        code = row["Vysledky_makrozbTyp"].strip()
        
        out["taxon"] = TAXON_MAP.get(raw_taxon, raw_taxon)
        # code = row["Vysledky_makrozbTyp"]
        out["element"] = ELEMENT_MAP.get(code, code)

        # Override both values when the original element code has a special rule.
        if code in ELEMENT_TAXON_OVERRIDES:
            out["taxon"], out["element"] = ELEMENT_TAXON_OVERRIDES[code]

        # Override taxon (and optionally element) when the original taxon has a special rule.
        if raw_taxon in TAXON_OVERRIDES:
            new_taxon, new_element = TAXON_OVERRIDES[raw_taxon]
            out["taxon"] = new_taxon
            if new_element is not None:
                out["element"] = new_element
        
        out["country"] = COUNTRY_MAP.get(row["Stat"], row["Stat"])
        metoda = (row.get("metoda") or "").strip()
        out["geochrontype"] = METODA_MAP.get(metoda, "")
        datace_c14 = (row.get("Datace C14") or "").strip()
        out["age_type"] = AGE_TYPE_MAP.get(datace_c14, "")
        out["value"] = "" if value is None else _text(value)
        out["units"] = units
        for column, raw_column in CONTACT_COLUMNS.items():
            out[column] = format_contact(row[raw_column])
            if row[raw_column].strip() and not out[column]:
                unreadable.add(row[raw_column])
        out_rows.append(out)
    return out_rows, unreadable


def main():
    raw_columns, rows = read_raw()
    out_rows, unreadable = add_columns(rows)
    with open(LONG, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(raw_columns) + ADDED_COLUMNS)
        writer.writeheader()
        writer.writerows(out_rows)
    samples = {r["Vzorky_Vzorek"] for r in out_rows}
    print(f"{len(rows)} rows, {len(samples)} samples; added {len(ADDED_COLUMNS)} columns")
    print(f"wrote {LONG.relative_to(ROOT)}")
    for text in sorted(unreadable):
        print(f"WARNING: could not read the contact {text!r}; left blank")


if __name__ == "__main__":
    main()
