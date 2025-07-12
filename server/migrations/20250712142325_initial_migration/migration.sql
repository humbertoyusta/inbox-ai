-- CreateTable
CREATE TABLE "Message" (
    "id" SERIAL NOT NULL,
    "source" TEXT NOT NULL,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,
    "content" TEXT NOT NULL,
    "entities" TEXT[],

    CONSTRAINT "Message_pkey" PRIMARY KEY ("id")
);
