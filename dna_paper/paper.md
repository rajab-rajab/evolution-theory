# DNA, RNA AND PROTEINS: THE MOLECULES THAT STORE, CARRY AND CARRY OUT THE INSTRUCTIONS OF LIFE

%% A research paper on what the three molecules are, how they were discovered, how a gene becomes a protein, how errors arise and are repaired, what one changed letter can do, and how the knowledge is used

%% 30 December 2026

## Abstract

Every living cell depends on three kinds of long molecule. **DNA** stores the instructions for building and running the cell. **RNA** carries copies of those instructions to the place where they are used, and does several other jobs. **Proteins** do most of the work: they build, move, carry, defend and speed up chemical reactions. This paper explains the three molecules together, in plain language, from their chemistry to their use in medicine.

It begins with the history of the discovery, from Friedrich Miescher's "nuclein" of 1869 to the complete human genome of 2022. It then describes the structure of each molecule and follows one real gene, the gene for the beta chain of human haemoglobin, through every step: 1,608 letters of DNA, 628 letters of messenger RNA, and a chain of 147 amino acids. It explains how DNA is copied, how errors are corrected, how genes are switched on and off, and how a change of a single letter causes sickle cell disease.

The paper also reports calculations made by the author's program *dna_tools.py*. Of the 549 possible one-letter changes to the words of the genetic code that stand for amino acids, 24.4% change nothing in the protein, 71.4% exchange one amino acid for another, and 4.2% create a stop signal. When the real code was compared with 1,000,000 codes made by shuffling the amino acids at random, only 122 limited the damage of errors as well as the real one. This agrees with published work.

The paper separates what is established from what is not. It is established that DNA carries heredity, how the code is read, and how proteins are made. It is not yet known how the code began, what much of the human genome does, or how to predict everything that a protein will do in a living cell. A final section considers the subject in the light of faith, and says plainly what the Quran does and does not say about it.

**Keywords:** DNA, RNA, protein, gene, genetic code, double helix, replication, transcription, translation, ribosome, amino acid, mutation, DNA repair, haemoglobin, sickle cell disease, CRISPR, mRNA vaccine, protein folding, human genome

## 1. Introduction

### 1.1 The question

A human being begins as one cell. From that cell come trillions of others: nerve, bone, blood, skin. The cell must therefore contain instructions, the instructions must be copied each time a cell divides, and something must read them and act on them. This paper asks how that is done.

The short answer has three parts:

- **DNA** is the store. It is stable, and it is copied with great accuracy.
- **RNA** is the working copy. It is made when needed and is soon broken down. Some RNA is also a tool in its own right.
- **Protein** is the product. Most of what a cell does is done by proteins.

### 1.2 The three molecules side by side

| Feature | DNA | RNA | Protein |
|---|---|---|---|
| Full name | Deoxyribonucleic acid | Ribonucleic acid | Protein (polypeptide) |
| Building block | Nucleotide | Nucleotide | Amino acid |
| Kinds of building block | 4: A, C, G, T | 4: A, C, G, U | 20 in the standard code |
| Sugar | Deoxyribose | Ribose | None |
| Usual form | Two strands, a double helix | One strand, folded on itself | One or more chains, folded into a shape |
| Typical length in human beings | Tens to hundreds of millions of pairs in one chromosome | From about 20 to many thousands of letters | Most often a few hundred amino acids |
| Life span | As long as the cell, with repair | Minutes to days | Minutes to years |
| Main work | Stores the instructions | Carries, reads and controls them | Does the work of the cell |

### 1.3 Method

This is a review of published research, with some calculations by the author.

- The details of the scientific papers in the reference list (authors, year, journal, volume and pages) were checked against the Crossref register or the journal's own record. The main figures quoted were compared with the abstract or the full text wherever these were open to read.
- The sequence of the beta-globin gene was taken from the public database of the National Center for Biotechnology Information (NCBI), records NM_000518.5 and NC_000011.10.
- The calculations were made with *dna_tools.py*, which is kept with this paper and can be run by anyone. Results from the program are marked as the author's calculation.
- The Arabic of the Quran is taken from the Tanzil Project's text by a program, not typed by hand. The translations are the author's own.

The author's papers *The Living Cell* and *Chemical Evolution* treat the cell as a whole and the origin of its chemistry. *Human Offspring from a Human Pair* deals with inheritance from two parents. This paper gives the molecules themselves a full account and refers to those papers where they say more.

## 2. How the three molecules were discovered

### 2.1 Proteins and "nuclein"

Proteins were known first. Chemists of the 18th and 19th centuries studied egg white, blood and gluten, and the word "protein", from a Greek word meaning "of first rank", came into use in 1838.

DNA was found in the winter of 1868 to 1869. **Friedrich Miescher**, a young Swiss doctor working in Tübingen, was studying white blood cells taken from pus on used bandages. From their nuclei he separated a substance that contained much phosphorus and was not a protein. He called it *nuclein*. He wondered whether it might have a part in heredity, but later gave up the idea (Dahm, 2008).

For the next 70 years most scientists believed that genes must be made of protein. Proteins have 20 different building blocks and DNA only four, so DNA seemed too simple to hold the instructions for life.

### 2.2 DNA is the material of heredity

Three pieces of work changed this view.

1. **Griffith, 1928.** Harmless bacteria, mixed with dead bacteria of a dangerous kind and injected into mice, became dangerous, and so did their descendants (Griffith, 1928). Something had passed from the dead to the living.
2. **Avery, MacLeod and McCarty, 1944.** They purified the substance that caused the change. It behaved as DNA, and enzymes that destroy DNA destroyed its effect (Avery et al., 1944).
3. **Hershey and Chase, 1952.** They marked the protein of a virus with radioactive sulphur and its DNA with radioactive phosphorus. When the virus infected bacteria, most of the DNA went in and most of the protein stayed outside (Hershey and Chase, 1952).

Meanwhile **Erwin Chargaff** had found a pattern. In the DNA of many species the amount of A is close to that of T, and the amount of G is close to that of C, while the share of each pair differs from one species to another (Chargaff, 1950).

### 2.3 The double helix

In April 1953 the journal *Nature* published three papers together. **James Watson and Francis Crick** proposed the double helix (Watson and Crick, 1953). **Maurice Wilkins** and his colleagues, and **Rosalind Franklin and Raymond Gosling**, gave the X-ray evidence for a helix (Wilkins et al., 1953; Franklin and Gosling, 1953). The model depended on that evidence. Franklin died in 1958, and the Nobel Prize of 1962 went to Crick, Watson and Wilkins. Her part was given too little credit for many years.

The structure explained Chargaff's pattern, since A always faces T and G always faces C. It also suggested at once how DNA could be copied, because each strand fixes the order of the other.

### 2.4 Reading the message

- **1949 to 1957: a gene and a protein.** Pauling and his colleagues showed that the haemoglobin of people with sickle cell disease is chemically different (Pauling et al., 1949). Ingram then showed that the difference is one amino acid (Ingram, 1957).
- **1958: copying.** Meselson and Stahl proved that each new double helix keeps one old strand and gains one new one (Meselson and Stahl, 1958).
- **1961: the messenger.** Brenner, Jacob and Meselson showed that a short-lived RNA carries the message from the genes to the ribosomes (Brenner et al., 1961).
- **1961: the code is read in threes.** Crick, Brenner and their colleagues added and removed letters in the DNA of a virus. One or two changes ruined the gene; three together could restore it (Crick et al., 1961).
- **1961: the first word.** Nirenberg and Matthaei made RNA containing only the letter U. It gave a protein containing only the amino acid phenylalanine. So UUU means phenylalanine (Nirenberg and Matthaei, 1961). All 64 words were known by 1966.

### 2.5 From one gene to whole genomes

Frederick Sanger's method of 1977 made it practical to read the order of letters in DNA (Sanger et al., 1977). A draft of the human genome was published in 2001 (International Human Genome Sequencing Consortium, 2001). About 8% remained unread, mostly in regions of repeated sequence. The first complete sequence of a human genome, with 3.055 billion pairs, came in 2022 (Nurk et al., 2022). It covered every chromosome except the Y.

## 3. DNA: the store

### 3.1 Four letters on two strands

DNA is a long chain of units called **nucleotides**. Each has three parts: a sugar (deoxyribose), a phosphate, and one of four **bases**: adenine (A), thymine (T), guanine (G) and cytosine (C). The sugars and phosphates are joined into a backbone, and the bases point inwards. The order of the bases is the message.

Two such chains wind round each other. A pairs with T by two hydrogen bonds, and G pairs with C by three. In each pair one base is large and the other small, so every pair has the same width, about 2 nanometres (millionths of a millimetre) across the whole helix. There are about 10 pairs in one turn. The two strands run in opposite directions; their ends are called 5′ and 3′ ("five prime" and "three prime").

![**Figure 1.** The structure of DNA. Left: the two strands laid flat, with the bases in pairs. Right: the same molecule in its twisted form.](Figure_DNA_Structure.png)

This structure has three results:

- **Any message can be written.** The backbone is the same whatever the order of the bases.
- **The message is held twice.** If one strand is damaged, the other shows what was there.
- **The strands can be parted.** Single hydrogen bonds are weak, so the helix can be opened. Together they are many, so it does not fall apart by itself.

### 3.2 How much there is

| Measure | Value | Source |
|---|---|---|
| Pairs in one complete human genome | 3.055 billion | Nurk et al. (2022) |
| Pairs in one body cell of a man; of a woman | 6.27 billion; 6.37 billion | Piovesan et al. (2019) |
| Length of that DNA, stretched out | 205 cm; 208 cm | Piovesan et al. (2019) |
| Mass of that DNA | about 6.4 to 6.5 picograms (millionths of a millionth of a gram) | Piovesan et al. (2019) |
| Share of G and C | 40.9% | Piovesan et al. (2019) |
| Genes that code for proteins | 19,969 (predicted) | Nurk et al. (2022) |
| Chromosomes in a body cell | 46 | Tjio and Levan (1956) |

From the figure of 40.9% Chargaff's pattern gives the share of each base: G and C about 20.45% each, and A and T about 29.55% each.

Each pair is one choice out of four, which is two *bits* of information. One genome of 3.055 billion pairs therefore holds at most about 6.1 billion bits, or 764 million bytes (author's calculation). A small memory card holds more. The wonder of the genome is not its size but what is done with it.

**A common claim corrected.** It is often said that the DNA of one human body would reach from the Earth to the Sun hundreds of times. That multiplies 2 metres by all the cells of the body. But of the 30 trillion cells about 90% belong to the blood line (Sender et al., 2016), and nearly all of these are red cells and platelets, which have no nucleus. With about 3 trillion cells that have a nucleus, the total is about 6 billion kilometres, or some 41 times the distance to the Sun (author's calculation). That is still remarkable.

### 3.3 Packing

Two metres of DNA must fit into a nucleus less than a hundredth of a millimetre wide. The DNA is wound round spools of protein called **histones**. Each spool with its DNA is a *nucleosome*: 146 pairs of DNA round a core of eight histone proteins (Luger et al., 1997). The string of spools is folded into loops and, when the cell divides, into the compact chromosomes seen under a microscope.

Packing also controls use. DNA that is tightly packed is hard to read, and its genes are mostly silent.

### 3.4 Not only in the nucleus

The mitochondria, which release energy from food, have a small circle of DNA of their own. In human beings it has 16,569 pairs as first published, and 37 genes (Anderson et al., 1981). It comes from the mother. In plants the chloroplasts also have DNA. Bacteria have no nucleus, and their DNA, usually one large circle, lies free in the cell. Some viruses have DNA; others use RNA for their genes.

## 4. RNA: the working copy and the tool

### 4.1 How RNA differs from DNA

RNA is close to DNA, with three differences:

1. Its sugar, ribose, has one more oxygen atom. This makes RNA easier to break.
2. It uses **uracil** (U) where DNA has thymine (T). U pairs with A.
3. It is usually a single strand, which folds back and pairs with itself, giving it a shape.

Because it breaks easily, RNA is a poor store and a good messenger. A message that lasts for ever cannot be changed; one that soon disappears lets the cell change its mind.

### 4.2 The main kinds of RNA

| Kind | Work |
|---|---|
| Messenger RNA (mRNA) | Carries the copy of a gene to the ribosome |
| Ribosomal RNA (rRNA) | Forms most of the ribosome and joins the amino acids together |
| Transfer RNA (tRNA) | Brings the right amino acid for each word of the message |
| Small nuclear RNA (snRNA) | Helps to cut out introns |
| MicroRNA (miRNA) | About 22 letters long; turns down chosen messages |
| Long non-coding RNA | Many kinds; some control genes, and the work of many is unknown |
| Guide RNA | In bacteria, leads the CRISPR proteins to the DNA of a virus |

Although the messenger is the most famous, it is the least in quantity. Roughly four fifths of the RNA in a cell is ribosomal, most of the rest is transfer RNA, and only a few per cent is messenger (Milo et al., 2010). The first RNA of which the full sequence was read was a transfer RNA from yeast, 77 letters long (Holley et al., 1965).

### 4.3 RNA that acts like an enzyme

Until 1982 it was thought that only proteins could speed up reactions in the cell. Then Thomas Cech's group found an RNA that cut and joined itself (Kruger et al., 1982), and Sidney Altman's group found an enzyme whose active part is RNA (Guerrier-Takada et al., 1983). Such RNAs are called **ribozymes**.

The most important ribozyme is the ribosome itself. When its atomic structure was solved in 2000, no protein was found near the place where amino acids are joined; that work is done by RNA (Ban et al., 2000; Nissen et al., 2000). Every protein in every living thing is made by an RNA machine.

### 4.4 RNA that silences

In 1993 a tiny RNA was found in a worm that controls a gene by pairing with its message (Lee et al., 1993). It was the first **microRNA**, and Victor Ambros and Gary Ruvkun received the Nobel Prize for this discovery in 2024. In 1998 Andrew Fire, Craig Mello and their colleagues showed that double-stranded RNA silences the gene that matches it (Fire et al., 1998). This is **RNA interference**. It is now used in research and in several medicines.

## 5. Proteins: the workers

### 5.1 Twenty amino acids

A protein is a chain of **amino acids**. All 20 in the standard code share the same core, and each has its own side group. The side groups decide how the chain behaves.

| Character of the side group | Amino acids |
|---|---|
| Avoid water | Alanine, valine, leucine, isoleucine, methionine, phenylalanine, tryptophan, proline |
| Mix with water, no charge | Serine, threonine, asparagine, glutamine, tyrosine, cysteine |
| Positive charge | Lysine, arginine, and histidine in part |
| Negative charge | Aspartic acid, glutamic acid |
| Smallest, very flexible | Glycine |

A 21st amino acid, selenocysteine, is used in a small number of human proteins, and a 22nd, pyrrolysine, in some microbes. The human body cannot make nine of the 20, or cannot make enough of them. These *essential* amino acids must come from food.

### 5.2 Four levels of structure

1. **Primary:** the order of the amino acids. This is what the gene fixes.
2. **Secondary:** local patterns, mainly the alpha helix, described by Pauling, Corey and Branson (1951), and the beta sheet.
3. **Tertiary:** the full folded shape of one chain.
4. **Quaternary:** several chains together. Haemoglobin has four.

The first protein whose order was read in full was insulin, by Sanger's group, a work completed in 1955 (Ryle et al., 1955). It has 51 amino acids in two chains. The first proteins whose shape was seen were myoglobin and haemoglobin (Kendrew et al., 1958; Perutz et al., 1960).

### 5.3 Folding

Most proteins work only when folded. In the usual fold, the side groups that avoid water gather inside and those that prefer it stay outside. Christian Anfinsen unfolded a small enzyme, took away the chemical that had unfolded it, and saw it fold again and recover its activity. He concluded that the order of the amino acids is enough to fix the shape (Anfinsen, 1973). Many larger proteins need help in the crowded cell, from other proteins called *chaperones*.

**A puzzle of numbers.** Suppose a chain of 100 amino acids had only three possible positions at each link. It would have 3 × 3 × 3 ..., one hundred times, or about 5 × 10^47 possible shapes. If it tried ten million million of them every second, it would need about 10^27 years (author's calculation). Yet real proteins of this size fold in a second or less. Cyrus Levinthal drew the conclusion that a protein does not search at random; it follows paths (Levinthal, 1968). Each small part that folds well makes the next step easier.

**Prediction.** For 50 years scientists tried to calculate the shape from the sequence. In 2020 the program **AlphaFold 2** did so for most test proteins with an accuracy close to experiment (Jumper et al., 2021). Demis Hassabis and John Jumper shared the Nobel Prize in Chemistry of 2024 for it, with David Baker, who was honoured for designing new proteins. The program learned from known proteins. It gives the shape well, but it is weaker on proteins that have no fixed shape or that change shape as they work, and it does not by itself explain *how* a protein folds.

**When folding goes wrong.** Misfolded proteins gather in clumps in the brain in Alzheimer's and Parkinson's diseases, though how far the clumps are the cause is still debated. In *prion* diseases a misfolded protein makes others misfold, and so the disease can spread without any DNA or RNA (Prusiner, 1982).

### 5.4 What proteins do

| Work | Example |
|---|---|
| Speed up reactions (enzymes) | Lactase, which splits the sugar of milk |
| Carry | Haemoglobin, which carries oxygen |
| Build | Collagen, in skin, bone and tendon |
| Move | Actin and myosin, in muscle |
| Defend | Antibodies |
| Signal | Insulin |
| Receive signals | Receptors on the surface of cells |
| Control genes | Transcription factors |
| Store | Ferritin, which stores iron |

**The power of enzymes.** One reaction needed for making the letters of DNA and RNA would take 78 million years, in water at room temperature, for half of the material to change. The enzyme for it makes it about 10^17 times faster, so that it takes a fraction of a second (Radzicka and Wolfenden, 1995). Without enzymes the chemistry of life would be possible but far too slow.

**Size and number.** The median length of a human protein is about 375 amino acids (Brocchieri and Karlin, 2005). The largest, titin, which works as a spring in muscle, has 34,350 in its standard form (UniProt, Q8WZ42). Milo (2013) estimates 2 to 4 million protein molecules in each cubic micrometre of a cell. A human cell of ordinary size therefore holds billions.

## 6. From gene to protein: one real gene followed step by step

### 6.1 The direction of the message

Crick called the rule of information flow the **central dogma**:

> DNA → RNA → protein

In its exact form it says that once sequence information has passed into protein, it cannot get out again (Crick, 1970). It does not say that RNA can never be copied back into DNA. That was found in 1970, in viruses that carry the enzyme **reverse transcriptase** (Baltimore, 1970; Temin and Mizutani, 1970). HIV works in this way. The discovery widened the picture without breaking Crick's rule, because it concerns DNA and RNA and not protein.

### 6.2 The gene for beta-globin

Haemoglobin, the red protein of the blood, has two alpha chains and two beta chains. The gene for the beta chain, called *HBB*, is on chromosome 11. Figure 2 follows it.

![**Figure 2.** From gene to protein: the human gene for beta-globin. The bars of the gene and the messenger are drawn to the same scale. The letters are the true beginning of the message.](Figure_From_Gene_to_Protein.png)

| Stage | Length | What happens |
|---|---|---|
| Gene in the DNA | 1,608 bases | Three exons (142, 223 and 263 bases) and two introns (130 and 850 bases) |
| Messenger RNA | 628 bases | The introns have been cut out: 142 + 223 + 263 = 628 |
| Coding part | 444 bases | 148 words of three letters, the last being the stop signal |
| First chain | 147 amino acids | Begins with methionine |
| Finished chain | 146 amino acids | The first methionine is removed |

So only 444 of the 1,608 bases, or 28%, spell out the protein. (The messenger also receives a cap at one end and a tail of many As at the other. These are not in the gene and are not counted here.)

### 6.3 Step 1: transcription

An enzyme called **RNA polymerase** binds near the start of the gene, opens the helix and builds an RNA copy, matching each base of one strand: A with U, T with A, G with C and C with G. Other proteins, the *transcription factors*, decide whether it starts.

### 6.4 Step 2: editing the copy

In 1977 two groups found that genes can be in pieces (Berget et al., 1977; Chow et al., 1977). The parts that are kept are **exons**; the parts between them, which are cut out, are **introns**. The cutting is called *splicing*. Many genes can be spliced in more than one way, so one gene can give several proteins. The 19,969 protein genes of the complete genome have 86,245 predicted transcripts, more than four for each gene on average (Nurk et al., 2022).

### 6.5 Step 3: translation

The message leaves the nucleus and meets a **ribosome**. It is read in groups of three letters, called **codons**. For each codon a transfer RNA with the matching three letters brings its amino acid. The ribosome joins the new amino acid to the chain and moves on by three letters. At a stop codon the chain is released.

The beginning of the beta-globin message reads:

> AUG GUG CAU CUG ACU CCU GAG GAG AAG UCU

and this is translated as:

> Met – Val – His – Leu – Thr – Pro – Glu – Glu – Lys – Ser

In mouse cells ribosomes were measured at about 5.6 amino acids a second (Ingolia et al., 2011). At that speed a beta-globin chain takes about 26 seconds, and titin about 1 hour 40 minutes (author's calculation). Many ribosomes read the same message at once, one behind another.

### 6.6 Step 4: finishing

The chain folds. Many proteins are then cut, or have sugars, phosphates or other groups added, and are sent to their place in the cell. The beta chain takes up a *haem*, a flat ring with an iron atom that holds the oxygen, and joins its partners. The finished haemoglobin has four chains and carries up to four molecules of oxygen.

## 7. The genetic code

### 7.1 The table

There are 4 × 4 × 4 = 64 codons. Sixty-one stand for amino acids and three mean "stop". AUG means methionine and is also the usual start signal.

| First letter | Second letter U | Second letter C | Second letter A | Second letter G |
|---|---|---|---|---|
| **U** | UUU, UUC: Phe; UUA, UUG: Leu | UCU, UCC, UCA, UCG: Ser | UAU, UAC: Tyr; UAA, UAG: **stop** | UGU, UGC: Cys; UGA: **stop**; UGG: Trp |
| **C** | CUU, CUC, CUA, CUG: Leu | CCU, CCC, CCA, CCG: Pro | CAU, CAC: His; CAA, CAG: Gln | CGU, CGC, CGA, CGG: Arg |
| **A** | AUU, AUC, AUA: Ile; AUG: Met, **start** | ACU, ACC, ACA, ACG: Thr | AAU, AAC: Asn; AAA, AAG: Lys | AGU, AGC: Ser; AGA, AGG: Arg |
| **G** | GUU, GUC, GUA, GUG: Val | GCU, GCC, GCA, GCG: Ala | GAU, GAC: Asp; GAA, GAG: Glu | GGU, GGC, GGA, GGG: Gly |

The code has four notable features:

- **It has spare words.** Leucine, serine and arginine have six codons each; methionine and tryptophan have one each.
- **It is not ambiguous.** In a given setting one codon has one meaning.
- **It has no commas.** The reading begins at the start codon and goes on in threes. If one letter is lost, every word after it changes.
- **It is nearly universal.** The same code serves bacteria, plants and human beings, which is why a bacterium can make human insulin. There are small exceptions. In human mitochondria, for example, UGA means tryptophan and not "stop" (NCBI, *The Genetic Codes*).

### 7.2 What a one-letter change does: a calculation

Each of the 61 codons for amino acids can be changed in nine ways, by putting one of three other letters in one of three places. This gives 549 possible changes. The program counted them all.

| Result of the change | In the whole code | In the beta-globin gene |
|---|---|---|
| Same amino acid (silent) | 134 (24.4%) | 323 (24.4%) |
| Another amino acid | 392 (71.4%) | 966 (73.0%) |
| A stop signal | 23 (4.2%) | 34 (2.6%) |
| Total | 549 | 1,323 |

The place matters. Of the 134 silent changes 126 are in the third letter, 8 in the first and none in the second. The third letter is the one that matters least.

These are the changes that are *possible*, each counted once. In nature some changes happen much more often than others, so the table does not give the share of real mutations.

### 7.3 Is the code a good one? A test with a million random codes

If a letter is misread, the harm is smaller when the wrong amino acid resembles the right one. Is the real code arranged to limit harm? David Haig and Laurence Hurst (1991) tested this by comparing it with random codes, and Stephen Freeland and Laurence Hurst (1998) went further. The author's program repeats the simpler test.

**Method.** The groups of codons are kept as they are, and so are the stop signals. The 20 amino acids are shuffled among the groups at random, 1,000,000 times. For each code the program takes every one-letter change that does not involve a stop, and measures how far it moves the amino acid on a scale of liking for water (Woese's *polar requirement*). The average of the squares of these moves is the "damage". A low figure is good.

![**Figure 3.** The real genetic code compared with 1,000,000 random codes. Each bar shows how many random codes in every thousand had that average damage.](Figure_Test_of_the_Genetic_Code.png)

**Result.** The real code scores 5.19. The random codes average 9.41. Only 122 of the 1,000,000 did as well as the real code or better, or about 1 in 8,200. Freeland and Hurst, who also allowed for the fact that some errors are commoner than others, found about 1 in a million.

**What this shows and does not show.** The arrangement of the code is very unlikely to be the result of blind shuffling. The test does not say what did arrange it. Most biologists explain it by selection among early codes, by chemical attraction between amino acids and their codons, or by the way the code grew. Crick (1968) thought that much of it might be a "frozen accident". A believer may see wisdom in the arrangement, and that is a judgement of faith which the calculation neither proves nor disproves. The test also used only one property of amino acids. The author's *Chemical Evolution* discusses the origin of the code more fully.

## 8. Copying DNA

### 8.1 How it is done

Before a cell divides, it copies all its DNA.

1. The enzyme **helicase** opens the helix, at many places at once in human chromosomes.
2. A short piece of RNA, a *primer*, is laid down, because the copying enzyme cannot start from nothing.
3. **DNA polymerase** adds letters, each matched to the old strand. It can build only in one direction, from 5′ to 3′. So one new strand is made in one run, and the other in short pieces.
4. The primers are replaced by DNA, and the enzyme **ligase** joins the pieces.

The result is two double helices, each with one old strand and one new, as Meselson and Stahl (1958) proved.

### 8.2 The problem of the ends

Because of the need for a primer, the very end of a straight chromosome cannot be fully copied, and it grows shorter at each division. The ends are protected by **telomeres**, a short sequence repeated many times. The enzyme **telomerase** can lengthen them again (Greider and Blackburn, 1985). It is active in the cells that give rise to eggs and sperm and in many stem cells, but hardly at all in most body cells. Most cancers switch it on again, which helps them to go on dividing.

### 8.3 Accuracy

Accuracy is reached in three stages: the enzyme chooses the right letter, checks it and removes it if it is wrong, and other proteins repair mismatches afterwards. The first stage alone makes about one error in every 10,000 to 100,000 letters (Kunkel, 2004). All three together make fewer than one in a billion (McCulloch and Kunkel, 2008).

What does this mean for a cell with 6.27 billion pairs? By the first stage alone, each copying would leave at least 62,700 errors. With all three it leaves about six at most (author's calculation). To compare: a typist who made one mistake in a billion letters would type about a thousand books of a million letters each with a single slip.

## 9. Damage, repair and mutation

### 9.1 DNA is always being damaged

Copying is not the only danger. Water, oxygen, sunlight, radiation and tobacco smoke all damage DNA. Even in a healthy cell between 2,000 and 10,000 bases a day come loose through the action of water alone (Lindahl, 1993, as given in the BioNumbers database). DNA is stable only because it is constantly repaired. The Nobel Prize in Chemistry of 2015 went to Tomas Lindahl, Paul Modrich and Aziz Sancar for discovering how.

| Kind of damage | Repair |
|---|---|
| One damaged or missing base | Base excision repair: the base is cut out and replaced |
| A bulge, such as that made by sunlight | Nucleotide excision repair: a short length of strand is replaced |
| A wrong letter after copying | Mismatch repair |
| Both strands broken | Joining the ends, or copying from the sister chromosome |

When repair fails, disease can follow. People born without nucleotide excision repair have *xeroderma pigmentosum* and develop skin cancer very easily in sunlight. Inherited faults in the genes *BRCA1* and *BRCA2*, which help to mend broken strands, raise the risk of breast and ovarian cancer.

### 9.2 Mutation

A lasting change in the DNA is a **mutation**. If it is in a body cell, it affects only that cell and its descendants, and may lead to cancer when it strikes the genes that control growth. If it is in an egg or a sperm, it can be passed on.

A study of 1,548 Icelandic people with both their parents found 108,778 new changes (Jónsson et al., 2017). This is about 70 for each child, or one letter in 90 million (author's calculation). The number rises with the age of the parents, by about 1.5 for each year of the father's age and 0.4 for each year of the mother's.

Most mutations have little or no effect, because most fall in DNA that has no known function, or are silent. Some do harm. A few help in a given setting. Mutation is thus the source of inherited disease and also of inherited variety.

### 9.3 How alike people are

A typical human genome differs from the reference genome at 4.1 to 5.0 million places (1000 Genomes Project Consortium, 2015). Out of about 3 billion that is roughly 0.15%, or one place in 600 to 750. Whatever their colour or country, all human beings share nearly all of their DNA.

## 10. One letter and a disease: sickle cell

### 10.1 The change

In the beta-globin gene the seventh codon is GAG, which stands for glutamic acid. In sickle cell disease the middle letter is changed and the codon is GTG (GUG in the messenger), which stands for valine. (As the first methionine is removed, this is the sixth amino acid of the finished chain, and older books call it position 6.)

![**Figure 4.** One changed letter in the beta-globin gene. The changed letter is in the red frame.](Figure_Sickle_Cell_Change.png)

Glutamic acid carries a charge and prefers water. Valine has no charge and avoids it. On the surface of haemoglobin the valine fits a hollow on a neighbouring molecule. When the blood gives up its oxygen, the molecules join into long stiff fibres, and the red cell bends into the shape of a sickle. Such cells block small vessels, causing severe pain and damage to organs, and they do not live long, causing anaemia.

This is the whole of the change: one letter out of the 3 billion. The program confirmed that replacing that A by T in the NCBI sequence changes one amino acid of the 147 and no other.

### 10.2 Why it is common

A person with one changed copy and one usual copy is mostly healthy, and is better protected against severe malaria (Allison, 1954). Two changed copies cause the disease. Where malaria is common the changed gene has therefore remained common. It is a clear case of natural selection in human beings, and a warning against calling a gene simply "good" or "bad".

If both parents carry one changed copy, each child has a chance of one in four of having the disease, one in two of being a carrier, and one in four of having two usual copies. This is why testing before marriage is advised, and in some countries required, where sickle cell disease and *thalassaemia*, a related disease, are common.

### 10.3 Treatment by editing

Before birth the body makes another form of haemoglobin, which does not sickle. After birth a protein called BCL11A turns it down. In a treatment reported in 2021 doctors took stem cells from the patient's own blood, used CRISPR to disable the switch for BCL11A in those cells, and returned them. The patient with sickle cell disease had no more crises during more than a year of follow-up (Frangoul et al., 2021). On 8 December 2023 the treatment, called Casgevy, became the first CRISPR medicine approved in the United States (FDA, 2023); Britain had approved it a few weeks before. It is costly and demanding, since the patient must first receive strong chemotherapy.

## 11. The control of genes

### 11.1 The same DNA in different cells

A nerve cell and a liver cell of one person have nearly the same DNA. They differ in which genes they use. François Jacob and Jacques Monod (1961) found the first clear example of a switch: a bacterium makes the enzymes for milk sugar only when that sugar is present. A protein, the *repressor*, sits on the DNA and blocks the gene, and it lets go when the sugar arrives.

### 11.2 Levels of control

| Level | How it works |
|---|---|
| Packing | Loosely packed DNA can be read; tightly packed DNA cannot |
| Marks on the DNA | Methyl groups on the letter C usually keep nearby genes silent (Bird, 2002) |
| Transcription factors | Proteins that start or stop the reading of a gene |
| Splicing | Different exons are kept in different tissues |
| MicroRNA | Blocks messages or marks them for destruction |
| Protein | Proteins are switched on and off, and broken down when no longer needed |

Chemical marks that change the use of genes without changing the letters are studied by **epigenetics**. They are copied when cells divide, and this is how a liver cell gives rise to liver cells. Most are wiped away and set again in the making of eggs and sperm and in the early embryo. Popular books sometimes claim that people regularly inherit the experiences of their grandparents through such marks. In plants and some animals there is good evidence for effects over several generations; in human beings the evidence is still weak.

### 11.3 What does the rest of the genome do?

Only one or two per cent of the human genome codes for protein. What of the rest?

- Some of it is certainly useful: switches for genes, genes for RNA, telomeres, and the regions that hold chromosomes during division.
- The **ENCODE** project (2012) reported some biochemical activity in 80% of the genome.
- Rands and colleagues (2014) estimated that only 8.2% has been kept from changing by natural selection.

These figures differ because they measure different things. To be copied into RNA now and then, or bound by a protein, is activity; it is not proof of usefulness. On the other hand, a sequence may be useful without having been preserved for long. About half of the genome consists of repeated sequences, many of which came from pieces of DNA that copy themselves. The old name "junk DNA" was too confident, and the claim that all of it is useful is also not proved. The honest statement is that the function of much of the genome is unknown, and that a large part may have none.

## 12. Using the knowledge

### 12.1 Reading and copying

- **PCR** (polymerase chain reaction) copies a chosen piece of DNA again and again (Saiki et al., 1985). Each round doubles it, so 30 rounds can turn one molecule into about a thousand million: 2 multiplied by itself 30 times is 1,073,741,824. It is used to find infections, to test for inherited disease and to study tiny traces.
- **Sequencing** has become so cheap that whole genomes are read in hospitals to find the cause of rare diseases, and tumours are read to choose a treatment.
- **Identification.** In 1985 Alec Jeffreys showed that patterns in DNA differ from person to person (Jeffreys et al., 1985). This is used to identify victims and offenders, and to establish parentage. Identical twins can hardly be told apart by it.
- **Ancient DNA.** DNA about two million years old has been recovered from the frozen ground of Greenland, showing a forest where there is now a cold desert (Kjær et al., 2022).

### 12.2 Making medicines

- **Insulin.** In 1979 scientists reported human insulin made by bacteria that had been given man-made genes for it (Goeddel et al., 1979). It came into medical use in 1982. Before that, insulin came from pigs and cattle, a matter of concern for Muslims and Jews among others.
- **mRNA vaccines.** Foreign RNA normally alarms the body's defences. Katalin Karikó, Drew Weissman and their colleagues found that small changes in its letters largely prevent this (Karikó et al., 2005). In a trial of more than 43,000 people, an mRNA vaccine was 95% effective in preventing Covid-19 in the first months (Polack et al., 2020). The RNA is broken down within days. It does not enter the nucleus and is not a means of changing a person's genes.

### 12.3 Editing DNA

**CRISPR** is part of the defence of bacteria against viruses. In 2012 the groups of Emmanuelle Charpentier and Jennifer Doudna showed that its protein Cas9 can be led by a short RNA to cut any chosen sequence of DNA (Jinek et al., 2012). When the cell mends the cut, a gene can be disabled or altered. Newer *base editors* change a single letter without cutting both strands.

In 2025 doctors reported the first treatment made for one patient alone: a baby with a severe, often deadly liver disease, who was given a base editor designed for that one mutation. The baby could then take more protein and needed less medicine. The authors say that longer observation is needed (Musunuru et al., 2025).

### 12.4 DNA as a store for human writing

In 2012 a book of 5.27 million bits was written into DNA and read back (Church et al., 2012). DNA is very compact and, if kept cold and dry, can last for thousands of years. Writing it is still slow and expensive.

### 12.5 Questions of right and wrong

The power to read and change DNA raises questions that science cannot settle by itself:

- **Treating a patient or changing descendants?** Editing body cells affects one person. Editing an embryo affects all who descend from it, who cannot be asked. In 2018 a scientist in China announced the birth of twins from edited embryos. He was widely condemned and was sent to prison.
- **Healing or improving?** Most people accept the treatment of disease. The choice of a child's height or colour is another matter.
- **Privacy.** A genome tells something about a person's relatives as well as the person.
- **Justice.** Treatments may cost more than most families, or most countries, can pay.

## 13. DNA, ancestry and origins

### 13.1 What DNA shows about families

DNA is a strong witness to near kinship. A child receives half of the nuclear DNA from each parent, and tests of parentage are very reliable. The author's *Human Offspring from a Human Pair* explains this in detail.

### 13.2 What biologists conclude about species, and the author's view

Biologists also compare the DNA of different species. All known life uses DNA, RNA, ribosomes and nearly the same code, and most biologists take this as strong evidence of common ancestry. The comparison of human and chimpanzee DNA found about 35 million single-letter differences and 5 million insertions and deletions (Chimpanzee Sequencing and Analysis Consortium, 2005). Nearly all biologists explain the likeness, and the pattern of shared errors in it, by a common ancestor.

The author accepts these measurements, but holds, on the ground of scripture, that human beings descend from Adam and Eve and have no ancestor in common with apes. On this view the likeness of the DNA reflects one Creator who used the same materials and a similar plan. The reader should know that this is a conclusion of faith and not a finding of genetics, and that it differs from the view of most biologists. The evidence on both sides is set out in the author's earlier paper.

### 13.3 Which came first?

Today DNA is needed to make proteins, and proteins are needed to copy DNA. How could such a circle begin? One widely held idea is that RNA came first, since it can both hold a message and act as an enzyme. This is the **RNA world** (Robertson and Joyce, 2012). The ribosome, with RNA at its heart, supports the idea. But nobody has shown a complete natural path from simple chemicals to a cell that copies itself. The question is open. *Chemical Evolution* and *The Origin of Life on Earth* describe the evidence and the difficulties.

## 14. Common misunderstandings

| Statement | Correction |
|---|---|
| "There is a gene for each trait." | Most traits, such as height, depend on many genes and on food, health and surroundings. |
| "DNA is a blueprint." | A blueprint shows the finished thing. DNA is closer to a recipe: a set of instructions to be carried out in order. |
| "More complex creatures have more DNA." | Not so. Some amphibians, fish and plants have many times as much DNA as human beings. |
| "All mutations are harmful." | Most have little or no effect, some harm, and a few help. |
| "Genes are destiny." | Some genes nearly always cause disease. Most only change the risk. |
| "Eating DNA from other species changes our genes." | We eat the DNA of plants and animals every day. It is digested. |
| "mRNA vaccines alter our DNA." | The RNA does not enter the nucleus and is soon broken down. |
| "Dominant genes are the commonest." | *Dominant* means that one copy is enough to show the effect. It says nothing of how common the gene is. |

## 15. The three molecules and faith

### 15.1 What the Quran says and does not say

The Quran does not mention DNA, RNA or proteins, and this paper does not claim that it does. The first readers could not have understood such a claim, and to tie a verse to a scientific theory is unwise, because theories change. What the Quran does is to invite people to look at creation, and at themselves:

> ﴿سَنُرِيهِمْ آيَاتِنَا فِي الْآفَاقِ وَفِي أَنفُسِهِمْ حَتَّىٰ يَتَبَيَّنَ لَهُمْ أَنَّهُ الْحَقُّ﴾ (41:53)

"We will show them Our signs in the horizons and within themselves until it becomes clear to them that it is the truth."

> ﴿قَالَ رَبُّنَا الَّذِي أَعْطَىٰ كُلَّ شَيْءٍ خَلْقَهُ ثُمَّ هَدَىٰ﴾ (20:50)

"He said: Our Lord is He who gave everything its form, then guided it."

> ﴿الَّذِي خَلَقَكَ فَسَوَّاكَ فَعَدَلَكَ ۝ فِي أَيِّ صُورَةٍ مَّا شَاءَ رَكَّبَكَ﴾ (82:7–8)

"Who created you, then proportioned you, then balanced you; in whatever form He willed He assembled you."

The classical commentators did not explain these verses by genes. Today's reader may reflect that every creature is given its form and is guided in its growth, and that a part of that guidance is written in its cells. This is a personal reflection and not an explanation of the verses.

The Quran also says that the human being was created "from a mingled drop" (76:2). The likeness of this to the joining of what comes from the father and the mother is discussed in *Human Offspring from a Human Pair*.

### 15.2 Variety as a sign

The Quran counts the variety of human beings among the signs of God:

> ﴿وَمِنْ آيَاتِهِ خَلْقُ السَّمَاوَاتِ وَالْأَرْضِ وَاخْتِلَافُ أَلْسِنَتِكُمْ وَأَلْوَانِكُمْ ۚ إِنَّ فِي ذَٰلِكَ لَآيَاتٍ لِّلْعَالِمِينَ﴾ (30:22)

"And of His signs is the creation of the heavens and the earth and the diversity of your languages and your colours. Indeed in that are signs for those who know."

Genetics adds a fact to this: the differences between peoples are small beside what they share (section 9.3). It gives no support to pride of race.

### 15.3 Does the code prove a Creator?

Some writers argue: a code always comes from a mind; DNA contains a code; therefore DNA comes from a mind. The author believes that God created life. But the argument, put in this way, is not a scientific proof. Its first statement is drawn from codes made by human beings, and whether it also holds for the code in living cells is the very point in question. Most biologists look for a natural origin of the code, and they have not yet found a complete one. An unsolved problem is not a proof for either side.

For the author faith rests on revelation and on the whole of creation and not on a gap in present knowledge. If the origin of the code is one day explained, it will be an account of *how*, and the believer will still see in it the work of God, as in the growth of a child in the womb, which science describes and the Quran calls His creation.

### 15.4 The limits of the molecule

DNA is not the person. Identical twins have nearly the same DNA and are two persons, each answerable for their own deeds. Nor does DNA contain the spirit, of which the Quran says:

> ﴿وَيَسْأَلُونَكَ عَنِ الرُّوحِ ۖ قُلِ الرُّوحُ مِنْ أَمْرِ رَبِّي وَمَا أُوتِيتُم مِّنَ الْعِلْمِ إِلَّا قَلِيلًا﴾ (17:85)

"They ask you about the spirit. Say: 'The spirit is of the command of my Lord, and you have been given only a little knowledge.'"

## 16. Open questions

1. **How did the code begin?** There are several theories and no agreed answer.
2. **What does the rest of the genome do?** Estimates of the useful part range from under a tenth to most of it, depending on what is meant by "useful".
3. **How do proteins behave in the living cell?** Shape can now be predicted well. Movement, partnership and the effect of a mutation are harder.
4. **How do many genes act together?** For most common diseases many small effects add up, and prediction for one person is still weak.
5. **How can editing be made safe and affordable?** Cuts in the wrong place, delivery to the right organ and cost are the chief problems.
6. **What do the thousands of long non-coding RNAs do?** Only a small part have been studied closely.

## 17. Conclusion

1. DNA, RNA and proteins form one system. DNA stores the instructions in the order of four letters, RNA copies and reads them, and proteins carry most of them out.
2. The path from gene to protein is known in detail. In the case followed here, 1,608 letters of DNA give 628 letters of RNA and 147 amino acids.
3. The genetic code limits the harm of errors. In the author's test only 122 of 1,000,000 random codes did as well.
4. DNA is damaged all the time and is stable only because it is repaired. About 70 new changes still pass to each child.
5. A single changed letter can cause a severe disease, and it has now become possible to treat such a disease by editing DNA.
6. The origin of the code and the work of much of the genome are not yet known.
7. The Quran does not teach molecular biology. It asks people to look at themselves and reflect, and for the author this study is one way of doing so.

## Appendix A. Timeline

| Year | Event |
|---|---|
| 1869 | Miescher separates "nuclein" (DNA) from white blood cells |
| 1928 | Griffith: a substance passes from dead bacteria to living ones |
| 1944 | Avery, MacLeod and McCarty: the substance is DNA |
| 1949 | Pauling and others: sickle cell anaemia is a disease of a molecule |
| 1950 | Chargaff: A equals T, and G equals C |
| 1951 | Pauling, Corey and Branson: the alpha helix |
| 1952 | Hershey and Chase: the genes of a virus are DNA |
| 1953 | Watson and Crick; Wilkins and others; Franklin and Gosling: the double helix |
| 1955 | Sanger's group completes the sequence of insulin |
| 1956 | Tjio and Levan: human beings have 46 chromosomes |
| 1958 | Meselson and Stahl: how DNA is copied; Kendrew: the shape of myoglobin |
| 1961 | Messenger RNA; the code is read in threes; the first word is read |
| 1970 | Reverse transcriptase: RNA copied into DNA |
| 1977 | Sanger's method of reading DNA; genes in pieces |
| 1982 | RNA that acts as an enzyme; human insulin from bacteria in medical use |
| 1985 | PCR; DNA fingerprints; telomerase |
| 1993 | The first microRNA |
| 1998 | RNA interference |
| 2000 | The atomic structure of the ribosome |
| 2001 | Draft of the human genome |
| 2012 | CRISPR-Cas9 as a tool for cutting DNA |
| 2020 | AlphaFold 2; the first mRNA vaccines |
| 2022 | The first complete human genome (without the Y chromosome) |
| 2023 | The first CRISPR medicine approved |
| 2025 | A gene-editing treatment made for one child |

## Appendix B. Glossary

- **Amino acid:** the building block of proteins.
- **Base:** one of the letters of DNA (A, C, G, T) or RNA (A, C, G, U).
- **Chromosome:** one long molecule of DNA with its proteins.
- **Codon:** three letters that stand for an amino acid or a stop.
- **CRISPR:** a defence system of bacteria, used as a tool for editing DNA.
- **Enzyme:** a molecule, usually a protein, that speeds up a chemical reaction.
- **Exon and intron:** the parts of a gene that are kept in the messenger, and the parts that are cut out.
- **Gene:** a length of DNA that is used to make a protein or a working RNA.
- **Genome:** the whole of the DNA of a living thing.
- **Mutation:** a lasting change in the DNA.
- **Nucleotide:** the unit of DNA and RNA: a sugar, a phosphate and a base.
- **Polymerase:** an enzyme that builds DNA or RNA.
- **Replication:** the copying of DNA into DNA.
- **Ribosome:** the machine of RNA and protein that builds proteins.
- **Transcription:** the copying of DNA into RNA.
- **Translation:** the reading of RNA to make protein.

## References

### History and structure

1. Dahm, R. (2008). Discovering DNA: Friedrich Miescher and the early years of nucleic acid research. *Human Genetics* 122, 565–581.
2. Griffith, F. (1928). The significance of pneumococcal types. *Journal of Hygiene* 27, 113–159.
3. Avery, O. T., MacLeod, C. M., and McCarty, M. (1944). Studies on the chemical nature of the substance inducing transformation of pneumococcal types. *Journal of Experimental Medicine* 79, 137–158.
4. Chargaff, E. (1950). Chemical specificity of nucleic acids and mechanism of their enzymatic degradation. *Experientia* 6, 201–209.
5. Hershey, A. D., and Chase, M. (1952). Independent functions of viral protein and nucleic acid in growth of bacteriophage. *Journal of General Physiology* 36, 39–56.
6. Watson, J. D., and Crick, F. H. C. (1953). Molecular structure of nucleic acids: a structure for deoxyribose nucleic acid. *Nature* 171, 737–738.
7. Wilkins, M. H. F., Stokes, A. R., and Wilson, H. R. (1953). Molecular structure of deoxypentose nucleic acids. *Nature* 171, 738–740.
8. Franklin, R. E., and Gosling, R. G. (1953). Molecular configuration in sodium thymonucleate. *Nature* 171, 740–741.
9. Tjio, J. H., and Levan, A. (1956). The chromosome number of man. *Hereditas* 42, 1–6.
10. Luger, K., et al. (1997). Crystal structure of the nucleosome core particle at 2.8 Å resolution. *Nature* 389, 251–260.

### RNA, the code and the making of proteins

11. Brenner, S., Jacob, F., and Meselson, M. (1961). An unstable intermediate carrying information from genes to ribosomes for protein synthesis. *Nature* 190, 576–581.
12. Crick, F. H. C., Barnett, L., Brenner, S., and Watts-Tobin, R. J. (1961). General nature of the genetic code for proteins. *Nature* 192, 1227–1232.
13. Nirenberg, M. W., and Matthaei, J. H. (1961). The dependence of cell-free protein synthesis in *E. coli* upon naturally occurring or synthetic polyribonucleotides. *PNAS* 47, 1588–1602.
14. Jacob, F., and Monod, J. (1961). Genetic regulatory mechanisms in the synthesis of proteins. *Journal of Molecular Biology* 3, 318–356.
15. Holley, R. W., et al. (1965). Structure of a ribonucleic acid. *Science* 147, 1462–1465.
16. Crick, F. H. C. (1968). The origin of the genetic code. *Journal of Molecular Biology* 38, 367–379.
17. Crick, F. (1970). Central dogma of molecular biology. *Nature* 227, 561–563.
18. Baltimore, D. (1970). Viral RNA-dependent DNA polymerase. *Nature* 226, 1209–1211.
19. Temin, H. M., and Mizutani, S. (1970). RNA-dependent DNA polymerase in virions of Rous sarcoma virus. *Nature* 226, 1211–1213.
20. Berget, S. M., Moore, C., and Sharp, P. A. (1977). Spliced segments at the 5′ terminus of adenovirus 2 late mRNA. *PNAS* 74, 3171–3175.
21. Chow, L. T., Gelinas, R. E., Broker, T. R., and Roberts, R. J. (1977). An amazing sequence arrangement at the 5′ ends of adenovirus 2 messenger RNA. *Cell* 12, 1–8.
22. Kruger, K., et al. (1982). Self-splicing RNA: autoexcision and autocyclization of the ribosomal RNA intervening sequence of *Tetrahymena*. *Cell* 31, 147–157.
23. Guerrier-Takada, C., et al. (1983). The RNA moiety of ribonuclease P is the catalytic subunit of the enzyme. *Cell* 35, 849–857.
24. Haig, D., and Hurst, L. D. (1991). A quantitative measure of error minimization in the genetic code. *Journal of Molecular Evolution* 33, 412–417.
25. Lee, R. C., Feinbaum, R. L., and Ambros, V. (1993). The *C. elegans* heterochronic gene *lin-4* encodes small RNAs with antisense complementarity to *lin-14*. *Cell* 75, 843–854.
26. Fire, A., et al. (1998). Potent and specific genetic interference by double-stranded RNA in *Caenorhabditis elegans*. *Nature* 391, 806–811.
27. Freeland, S. J., and Hurst, L. D. (1998). The genetic code is one in a million. *Journal of Molecular Evolution* 47, 238–248.
28. Ban, N., et al. (2000). The complete atomic structure of the large ribosomal subunit at 2.4 Å resolution. *Science* 289, 905–920.
29. Nissen, P., et al. (2000). The structural basis of ribosome activity in peptide bond synthesis. *Science* 289, 920–930.
30. Bird, A. (2002). DNA methylation patterns and epigenetic memory. *Genes & Development* 16, 6–21.
31. Ingolia, N. T., Lareau, L. F., and Weissman, J. S. (2011). Ribosome profiling of mouse embryonic stem cells reveals the complexity and dynamics of mammalian proteomes. *Cell* 147, 789–802.
32. Robertson, M. P., and Joyce, G. F. (2012). The origins of the RNA world. *Cold Spring Harbor Perspectives in Biology* 4, a003608.

### Proteins

33. Pauling, L., Corey, R. B., and Branson, H. R. (1951). The structure of proteins: two hydrogen-bonded helical configurations of the polypeptide chain. *PNAS* 37, 205–211.
34. Ryle, A. P., Sanger, F., Smith, L. F., and Kitai, R. (1955). The disulphide bonds of insulin. *Biochemical Journal* 60, 541–556.
35. Kendrew, J. C., et al. (1958). A three-dimensional model of the myoglobin molecule obtained by X-ray analysis. *Nature* 181, 662–666.
36. Perutz, M. F., et al. (1960). Structure of haemoglobin: a three-dimensional Fourier synthesis at 5.5-Å resolution, obtained by X-ray analysis. *Nature* 185, 416–422.
37. Levinthal, C. (1968). Are there pathways for protein folding? *Journal de Chimie Physique* 65, 44–45.
38. Anfinsen, C. B. (1973). Principles that govern the folding of protein chains. *Science* 181, 223–230.
39. Prusiner, S. B. (1982). Novel proteinaceous infectious particles cause scrapie. *Science* 216, 136–144.
40. Radzicka, A., and Wolfenden, R. (1995). A proficient enzyme. *Science* 267, 90–93.
41. Brocchieri, L., and Karlin, S. (2005). Protein length in eukaryotic and prokaryotic proteomes. *Nucleic Acids Research* 33, 3390–3400.
42. Milo, R., et al. (2010). BioNumbers: the database of key numbers in molecular and cell biology. *Nucleic Acids Research* 38, D750–D753.
43. Milo, R. (2013). What is the total number of protein molecules per cell volume? A call to rethink some published values. *BioEssays* 35, 1050–1055.
44. Jumper, J., et al. (2021). Highly accurate protein structure prediction with AlphaFold. *Nature* 596, 583–589.

### Copying, repair and mutation

45. Meselson, M., and Stahl, F. W. (1958). The replication of DNA in *Escherichia coli*. *PNAS* 44, 671–682.
46. Greider, C. W., and Blackburn, E. H. (1985). Identification of a specific telomere terminal transferase activity in *Tetrahymena* extracts. *Cell* 43, 405–413.
47. Lindahl, T. (1993). Instability and decay of the primary structure of DNA. *Nature* 362, 709–715.
48. Kunkel, T. A. (2004). DNA replication fidelity. *Journal of Biological Chemistry* 279, 16895–16898.
49. McCulloch, S. D., and Kunkel, T. A. (2008). The fidelity of DNA synthesis by eukaryotic replicative and translesion synthesis polymerases. *Cell Research* 18, 148–161.
50. Jónsson, H., et al. (2017). Parental influence on human germline de novo mutations in 1,548 trios from Iceland. *Nature* 549, 519–522.

### Genomes

51. Sanger, F., Nicklen, S., and Coulson, A. R. (1977). DNA sequencing with chain-terminating inhibitors. *PNAS* 74, 5463–5467.
52. Anderson, S., et al. (1981). Sequence and organization of the human mitochondrial genome. *Nature* 290, 457–465.
53. International Human Genome Sequencing Consortium (2001). Initial sequencing and analysis of the human genome. *Nature* 409, 860–921.
54. Chimpanzee Sequencing and Analysis Consortium (2005). Initial sequence of the chimpanzee genome and comparison with the human genome. *Nature* 437, 69–87.
55. ENCODE Project Consortium (2012). An integrated encyclopedia of DNA elements in the human genome. *Nature* 489, 57–74.
56. Rands, C. M., Meader, S., Ponting, C. P., and Lunter, G. (2014). 8.2% of the human genome is constrained: variation in rates of turnover across functional element classes in the human lineage. *PLoS Genetics* 10, e1004525.
57. 1000 Genomes Project Consortium (2015). A global reference for human genetic variation. *Nature* 526, 68–74.
58. Sender, R., Fuchs, S., and Milo, R. (2016). Revised estimates for the number of human and bacteria cells in the body. *PLoS Biology* 14, e1002533.
59. Piovesan, A., et al. (2019). On the length, weight and GC content of the human genome. *BMC Research Notes* 12, 106.
60. Kjær, K. H., et al. (2022). A 2-million-year-old ecosystem in Greenland uncovered by environmental DNA. *Nature* 612, 283–291.
61. Nurk, S., et al. (2022). The complete sequence of a human genome. *Science* 376, 44–53.

### Medicine and technology

62. Pauling, L., Itano, H. A., Singer, S. J., and Wells, I. C. (1949). Sickle cell anemia, a molecular disease. *Science* 110, 543–548.
63. Allison, A. C. (1954). Protection afforded by sickle-cell trait against subtertian malarial infection. *British Medical Journal* 1, 290–294.
64. Ingram, V. M. (1957). Gene mutations in human haemoglobin: the chemical difference between normal and sickle cell haemoglobin. *Nature* 180, 326–328.
65. Goeddel, D. V., et al. (1979). Expression in *Escherichia coli* of chemically synthesized genes for human insulin. *PNAS* 76, 106–110.
66. Jeffreys, A. J., Wilson, V., and Thein, S. L. (1985). Individual-specific "fingerprints" of human DNA. *Nature* 316, 76–79.
67. Saiki, R. K., et al. (1985). Enzymatic amplification of β-globin genomic sequences and restriction site analysis for diagnosis of sickle cell anemia. *Science* 230, 1350–1354.
68. Karikó, K., Buckstein, M., Ni, H., and Weissman, D. (2005). Suppression of RNA recognition by Toll-like receptors: the impact of nucleoside modification and the evolutionary origin of RNA. *Immunity* 23, 165–175.
69. Church, G. M., Gao, Y., and Kosuri, S. (2012). Next-generation digital information storage in DNA. *Science* 337, 1628.
70. Jinek, M., et al. (2012). A programmable dual-RNA-guided DNA endonuclease in adaptive bacterial immunity. *Science* 337, 816–821.
71. Polack, F. P., et al. (2020). Safety and efficacy of the BNT162b2 mRNA Covid-19 vaccine. *New England Journal of Medicine* 383, 2603–2615.
72. Frangoul, H., et al. (2021). CRISPR-Cas9 gene editing for sickle cell disease and β-thalassemia. *New England Journal of Medicine* 384, 252–260.
73. FDA (2023). FDA approves first gene therapies to treat patients with sickle cell disease. Press announcement, 8 December 2023. www.fda.gov.
74. Musunuru, K., et al. (2025). Patient-specific in vivo gene editing to treat a rare genetic disease. *New England Journal of Medicine* 392, 2235–2243.

### Databases and texts

75. NCBI. Records NM_000518.5 and NC_000011.10 (human *HBB*). *The Genetic Codes*. www.ncbi.nlm.nih.gov.
76. UniProt. Record Q8WZ42 (human titin). www.uniprot.org.
77. The Holy Quran. Arabic text from the Tanzil Project (tanzil.net), Simple text. Verses 17:85; 20:50; 30:22; 41:53; 76:2; 82:7–8.
