# summarize_tool.py
book_summaries_dict = {
    "1984": (
        "În Oceania, Partidul controlează fiecare aspect al vieții prin supraveghere, "
        "cenzură și rescrierea trecutului. Winston Smith încearcă să-și păstreze umanitatea "
        "și adevărul într-un sistem care pedepsește gândirea liberă. Relația lui cu Julia devine "
        "un act de rebeliune, dar mecanismele de represiune ale Partidului sunt necruțătoare. "
        "Romanul examinează manipularea, frica și fragilitatea libertății."
    ),
    "The Hobbit": (
        "Bilbo Baggins, un hobbit comod, pornește alături de pitici și Gandalf către Muntele "
        "Singuratic pentru a recupera comoara furată de Smaug. Deși ezitant la început, Bilbo își descoperă "
        "curajul și istețimea, devenind pivotul expediției. Aventurile trec prin păduri întunecate, troli, "
        "goblini și elfi, iar Inelul găsit îi schimbă soarta. O poveste despre prietenie, maturizare și "
        "descoperirea propriei valori."
    ),
    "To Kill a Mockingbird": (
        "În sudul american al anilor ’30, Scout Finch vede lumea prin inocența copilăriei în timp ce tatăl ei, "
        "avocatul Atticus, apără un bărbat de culoare acuzat pe nedrept. Procesul dezvăluie prejudecăți, "
        "nedreptăți și curaj moral. Prietenia copiilor, misterul din jurul lui Boo Radley și lecțiile de empatie "
        "formează o narațiune sensibilă despre justiție și umanitate."
    ),
    "Brave New World": (
        "O societate ultra-organizatã produce oameni pe benzi și le condiționează fericirea prin droguri și loisir. "
        "Bernard Marx și John „Sălbaticul” pun sub semnul întrebării prețul stabilității: libertatea, "
        "autenticitatea și suferința umană sunt eliminate în favoarea conformismului. Romanul critică consumerismul, "
        "ingineria socială și pierderea individualității."
    ),
    "Harry Potter and the Sorcerer's Stone": (
        "Harry, băiat orfan crescut de rude abuzive, află că este vrăjitor și ajunge la Hogwarts. Acolo își face "
        "prieteni, învață magie și descoperă legătura cu Lord Voldemort. Misterul Piatrei Filozofale îi testează "
        "curajul și loialitatea. O călătorie inițiatică despre prietenie, identitate și alegerea binelui."
    ),
    "The Catcher in the Rye": (
        "Holden Caulfield povestește câteva zile de rătăcire prin New York după exmatriculare, încercând să-și păstreze "
        "autenticitatea într-o lume pe care o consideră ipocrită. Monologul lui interior dezvăluie vulnerabilitate, "
        "cinism și dorința de a proteja inocența. Roman despre alienare, trecerea la maturitate și sens."
    ),
    "The Great Gatsby": (
        "Nick Carraway observă obsesia lui Jay Gatsby pentru Daisy, pe fundalul luxului anilor ’20. În spatele petrecerilor "
        "sclipitoare se ascund iluzii, dorințe neîmplinite și diferențe de clasă. Căutarea visului american devine o tragedie "
        "despre iubire idealizată și coruperea aspirațiilor."
    ),
    "Fahrenheit 451": (
        "Într-un viitor în care cărțile sunt interzise, pompierul Montag arde volume și idei. O întâlnire cu o tânără nonconformistă "
        "și descoperirea lecturii îi zdruncină loialitatea. Pe măsură ce regimul controlează informația, Montag alege cunoașterea "
        "și libertatea gândirii, chiar cu prețul fugii. Un manifest împotriva cenzurii și apatiei."
    ),
    "The Fellowship of the Ring": (
        "Frodo primește misiunea de a distruge Inelul Suprem pentru a împiedica revenirea Întunecatului Stăpân. Alături de Frăție, "
        "străbate tărâmuri primejdioase, ispite și trădări. Prietenia, sacrificiul și destinul se împletesc într-o epopee despre "
        "rezistența binelui în fața răului."
    ),
    "Animal Farm": (
        "Animalele alungă fermierul pentru a crea o societate dreaptă, dar porcii preiau puterea și o deturnează. Pe măsură ce "
        "lozincile se schimbă, idealurile revoluției sunt trădate. O satiră tăioasă despre corupție, propagandă și natura puterii."
    ),
}



def get_summary_by_title(title: str) -> str:
    """Returnează rezumatul detaliat al unei cărți dacă titlul există."""
    return book_summaries_dict.get(title, "Rezumat detaliat indisponibil.")
