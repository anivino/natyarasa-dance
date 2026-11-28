const performanceBase = "/performances";

// Every featured video is described by its YouTube ID so the link and the thumbnail can never
// point at different videos. Use the public ID (the part after "watch?v="), not a YouTube
// Studio address: Studio links only open for the channel owner. The video must be Public or
// Unlisted on YouTube, otherwise visitors get a grey placeholder and a dead link.
function youtubeVideo(id: string, title: string, description: string) {
  return {
    id,
    title,
    description,
    thumbnail: `https://img.youtube.com/vi/${id}/hqdefault.jpg`,
    url: `https://www.youtube.com/watch?v=${id}`,
  };
}

export const siteContent = {
  schoolName: "Natyarasa School Of Arts",
  teacherName: "Anisha Sundaram",
  heroTitle: "Natyarasa School Of Arts",
  heroSubtitle: "Classical Indian Dance Academy by Anisha Sundaram",
  heroDescription:
    "Natyarasa nurtures Bharatanatyam and Kathak students through discipline, artistry, tradition, and performance excellence. Every class is designed to build strong technique, cultural understanding, expressive confidence, and the grace required for the stage.",
  bannerImage: {
    alt: "Natyarasa School Of Arts banner colour reference",
    src: "/images/Website color tone.jpeg",
  },
  // Web-sized copies (2400px wide) of SAI_2575.JPG and 350A6661.JPG from photo-originals/.
  // The 6720px camera originals took the server about eight seconds to resize, so the photos
  // appeared late.
  heroImage: {
    alt: "Anisha Sundaram performing Indian classical dance",
    src: "/images/hero-anisha-sundaram.jpg",
  },
  aboutImage: {
    alt: "Anisha Sundaram in classical dance performance",
    src: "/images/about-anisha-sundaram.jpg",
  },
  highlights: [
    ["25+", "years as an Indian classical dancer"],
    ["2", "classical dance specialisms"],
    ["7", "graded examination levels"],
  ],
  teacherHighlights: [
    "25 years as an Indian classical dancer",
    "Specializes in Bharatanatyam and Kathak",
    "Performed on prestigious stages worldwide",
    "Young Artist Scholarship Holder awarded by Ministry of Human Resources Development, Department of Culture, Govt. of India",
    "Doordarshan Graded Artist",
  ],
  qualifications: ["Masters in Bharatanatyam", "PG Diploma in Kathak"],
  courses: [
    {
      title: "Foundation Years",
      description:
        "A graceful entry into Indian classical dance, introducing posture, rhythm, adavus, hand gestures, expression, discipline, and stage confidence through age-appropriate Bharatanatyam and Kathak foundations.",
      accent: "Rhythm, posture, expression",
    },
    {
      title: "Graded Examination Course, Grade 1-7",
      description:
        "A structured pathway for students progressing through graded classical dance training, with focused technique, theory, repertoire, musicality, abhinaya, and performance readiness at each level.",
      accent: "Grade 1 to Grade 7",
    },
    {
      title: "Intensive Classes",
      description:
        "Focused coaching for committed students preparing for examinations, performances, repertoire refinement, stage presentation, and deeper artistic development.",
      accent: "Focused performance coaching",
    },
  ],
  terms: [
    {
      title: "Term 1",
      dates: "October 1st to December 22nd",
      focus: "Autumn training, Diwali season, foundations, rhythm, and early repertoire.",
    },
    {
      title: "Term 2",
      dates: "January 7th to March 29th",
      focus: "Technique development, graded preparation, expression, and repertoire confidence.",
    },
    {
      title: "Term 3",
      dates: "April 13th to July 12th",
      focus: "Performance preparation, stage craft, refinement, and summer progression.",
    },
  ],
  holidays: ["Diwali", "Christmas", "Easter", "Summer holiday"],
  feeNote: "Fee structure shall be shared on request. Please contact us.",
  // width/height are each file's real pixel size. The gallery shapes every card from them so
  // group photos are shown whole instead of being cropped to a fixed frame.
  gallery: [
    {
      title: "Classical Stage Presence",
      image: `${performanceBase}/performances-1.jpeg`,
      alt: "Classical dance stage performance",
      width: 1600,
      height: 1200,
    },
    {
      title: "Bharatanatyam Repertoire",
      image: `${performanceBase}/performance 2.jpeg`,
      alt: "Bharatanatyam performer in costume",
      width: 1600,
      height: 1204,
    },
    {
      title: "Student Performance Culture",
      image: `${performanceBase}/3.jpeg`,
      alt: "Indian classical dance performance moment",
      width: 1600,
      height: 1205,
    },
    {
      title: "Expression And Rhythm",
      image: `${performanceBase}/4.jpeg`,
      alt: "Expressive classical dance performance",
      width: 1600,
      height: 657,
    },
    {
      title: "Natyarasa Performances",
      image: `${performanceBase}/5.jpeg`,
      alt: "Natyarasa students performing on stage",
      width: 1600,
      height: 1371,
    },
    {
      title: "Stage Memories",
      image: `${performanceBase}/6.jpeg`,
      alt: "Student performance photography",
      width: 1600,
      height: 900,
    },
  ],
  // Two earlier entries (RSfaGZ9jQnM "Performance Highlight" and rhT2WGcXHNg "Natyarasa Video")
  // were removed on 28 Nov 2026 because both videos are private on YouTube. Add them back with
  // youtubeVideo(...) once they are set to Public or Unlisted.
  videos: [
    youtubeVideo(
      "gXYY8JE3K7I",
      "Bharatanatyam Performance",
      "Watch Natyarasa performance and repertoire highlights.",
    ),
    youtubeVideo(
      "ACaVFyISfnM",
      "Kathak And Rhythm",
      "Rhythm, footwork, and expressive classical training.",
    ),
    youtubeVideo(
      "154An571eKk",
      "Student Showcase",
      "A stage showcase from the Natyarasa performance archive.",
    ),
    youtubeVideo(
      "8_DVxtAPmbY",
      "Classical Dance Feature",
      "A featured Natyarasa video from the YouTube collection.",
    ),
    youtubeVideo(
      "RV2UyapUcz0",
      "Pranavalaya Dance Video",
      "A Natyarasa dance video set to the song Pranavalaya.",
    ),
    youtubeVideo(
      "A6lE5f4Ao3U",
      "Stage Presentation",
      "Classical dance presentation and performance practice.",
    ),
    youtubeVideo(
      "fP6NOoMMYKE",
      "Performance Archive",
      "A recorded performance from Natyarasa School Of Arts.",
    ),
  ],
  recognitions: [
    "Student stage performances across cultural and community programmes",
    "Class milestones and graded progression celebrated through performance",
    "Group showcases highlighting discipline, rhythm, expression, and confidence",
    "Performance memories from Natyarasa school events and public programmes",
    "Recognition of students' continued growth in Bharatanatyam and Kathak",
  ],
  performancePhotos: [
    {
      title: "Performance Moment",
      image: `${performanceBase}/PHOTO-2026-04-27-11-04-40.jpg`,
      alt: "Natyarasa performance photograph",
      width: 1600,
      height: 1067,
    },
    {
      title: "Stage Presentation",
      image: `${performanceBase}/PHOTO-2026-04-27-11-02-24.jpg`,
      alt: "Natyarasa stage presentation photograph",
      width: 1600,
      height: 1067,
    },
    {
      title: "Classical Showcase",
      image: `${performanceBase}/PHOTO-2026-04-27-11-01-39.jpg`,
      alt: "Natyarasa classical dance showcase",
      width: 1600,
      height: 1067,
    },
    {
      title: "Student Performance",
      image: `${performanceBase}/PHOTO-2026-04-27-11-02-43.jpg`,
      alt: "Natyarasa student performance",
      width: 1600,
      height: 1067,
    },
    {
      title: "Performance Archive",
      image: `${performanceBase}/PHOTO-2026-04-27-11-03-05.jpg`,
      alt: "Natyarasa performance archive photograph",
      width: 1066,
      height: 1600,
    },
    {
      title: "Stage Memory",
      image: `${performanceBase}/PHOTO-2026-04-27-11-03-20.jpg`,
      alt: "Natyarasa stage memory photograph",
      width: 1200,
      height: 1600,
    },
    {
      title: "Performance Gallery",
      image: `${performanceBase}/8.jpeg`,
      alt: "Natyarasa performance gallery photograph",
      width: 1067,
      height: 1600,
    },
  ],
  faqs: [
    {
      question: "Which dance forms are taught at Natyarasa School Of Arts?",
      answer:
        "The school specializes in Bharatanatyam and Kathak, with structured training led by Anisha Sundaram.",
    },
    {
      question: "Who can join the Foundation Years course?",
      answer:
        "Foundation Years is suitable for new students who are beginning classical dance and need a strong grounding in rhythm, posture, gestures, expression, and discipline.",
    },
    {
      question: "Is there a graded examination pathway?",
      answer:
        "Yes. Students can progress through the Graded Examination Course from Grade 1 to Grade 7 with technique, theory, repertoire, and performance preparation.",
    },
    {
      question: "How many terms are there each year?",
      answer:
        "There are three terms per year: October 1st to December 22nd, January 7th to March 29th, and April 13th to July 12th.",
    },
    {
      question: "When are holidays observed?",
      answer:
        "The annual calendar includes breaks for Diwali, Christmas, Easter, and the summer holiday.",
    },
    {
      question: "How do I find out the fee structure?",
      answer:
        "Fee structure shall be shared on request. Please contact the school using the enquiry form, email, phone, or WhatsApp details.",
    },
    {
      question: "Can students prepare for performances?",
      answer:
        "Yes. Training includes performance discipline, stage presentation, repertoire refinement, and preparation for school and cultural programmes.",
    },
  ],
  // Shown in the footer, the privacy notice (/privacy) and the cookie page (/cookies).
  legal: {
    // The organisation responsible for personal data (the "controller").
    controllerName: "Natyarasa School Of Arts",
    // Postal address of the business. UK law (Electronic Commerce Regulations 2002, reg. 6)
    // requires a geographic address on a business website. The line stays hidden while this
    // is empty, so fill it in before relying on the site for compliance.
    postalAddress: "",
    // ICO data protection registration number, if the school is registered. Hidden while empty.
    icoRegistrationNumber: "",
    // How long enquiry details are kept after the last contact when the person does not enrol.
    // The privacy notice promises this, so enquiries older than this must really be deleted.
    enquiryRetentionMonths: 12,
    lastUpdated: "28 November 2026",
  },
  contact: {
    email: "info@natyarasa.co.uk",
    location: "United Kingdom",
    phone: "+44-(0)7879910869",
    phoneHref: "+447879910869",
    whatsapp: "+44-(0)7879910869",
    whatsappHref: "447879910869",
    instagram: "https://www.instagram.com/natyarasa_school_of_arts",
    instagramHandle: "natyarasa_school_of_arts",
  },
};
